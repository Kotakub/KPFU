import socket
import threading
import hashlib
import sqlite3
import secrets
from datetime import datetime, timedelta
import rsa


class AuthSystem:
    def __init__(self):
        pass

    def get_connection(self):
        """Создает новое соединение с базой данных для текущего потока"""
        conn = sqlite3.connect("auth_database.db", check_same_thread=False)
        return conn

    def init_database(self, conn):
        """Инициализация базы данных"""
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                public_key TEXT NOT NULL,
                private_key TEXT NOT NULL,
            )
        """
        )
        conn.commit()

    def hash_password(self, password):
        """Хеширование пароля с помощью SHA-1"""
        return hashlib.sha1(password.encode()).hexdigest()

    def generate_rsa_keys(self):
        """Генерация RSA ключей"""
        (pub_key, priv_key) = rsa.newkeys(512)
        pub_key_pem = pub_key.save_pkcs1().decode("utf-8")
        priv_key_pem = priv_key.save_pkcs1().decode("utf-8")
        return pub_key_pem, priv_key_pem

    def register_user(self, username, password):
        """Регистрация нового пользователя"""
        conn = self.get_connection()
        try:
            self.init_database(conn)
            cursor = conn.cursor()

            # Хешируем пароль
            password_hash = self.hash_password(password)

            # Генерируем RSA ключи
            public_key, private_key = self.generate_rsa_keys()

            # Сохраняем пользователя в базу данных
            cursor.execute(
                """
                INSERT INTO users (username, password_hash, public_key, private_key)
                VALUES (?, ?, ?, ?)
            """,
                (username, password_hash, public_key, private_key),
            )

            conn.commit()
            return True, "Регистрация успешна"
        except sqlite3.IntegrityError:
            return False, "Пользователь уже существует"
        except Exception as e:
            print(f"Ошибка при регистрации: {e}")
            return False, f"Ошибка при регистрации: {e}"
        finally:
            conn.close()

    def get_user_by_username(self, username):
        """Получение данных пользователя по имени"""
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM users WHERE username = ?
            """,
                (username,),
            )
            return cursor.fetchone()
        finally:
            conn.close()


class AuthServer:
    def __init__(self, host="localhost", port=12345):
        self.host = host
        self.port = port
        self.auth_system = AuthSystem()
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

        # Словарь для хранения текущих вызовов по username
        self.current_challenges = {}

    def start_server(self):
        """Запуск сервера"""
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            print(f"Сервер запущен на {self.host}:{self.port}")

            while True:
                client_socket, address = self.server_socket.accept()
                print(f"Подключен клиент: {address}")

                # Обрабатываем клиента в отдельном потоке
                client_thread = threading.Thread(
                    target=self.handle_client, args=(client_socket, address)
                )
                client_thread.daemon = True
                client_thread.start()

        except Exception as e:
            print(f"Ошибка сервера: {e}")
        finally:
            self.server_socket.close()

    def handle_client(self, client_socket, address):
        """Обработка клиентского соединения"""
        try:
            while True:
                # Получаем команду от клиента
                data = client_socket.recv(1024).decode("utf-8")
                if not data:
                    break

                print(f"Получено от {address}: {data}")

                # Обрабатываем команду
                response = self.process_command(data)
                client_socket.send(response.encode("utf-8"))

        except Exception as e:
            print(f"Ошибка обработки клиента {address}: {e}")
        finally:
            client_socket.close()
            print(f"Клиент {address} отключен")

    def create_challenge_word(self, username):
        """Создание слова-вызова с временной меткой"""
        # Проверяем существование пользователя
        user = self.auth_system.get_user_by_username(username)
        if not user:
            return None, "Пользователь не найден"

        challenge = secrets.token_hex(16)  # Случайная строка
        timestamp = datetime.now().isoformat()
        challenge_data = f"{challenge}:{timestamp}"

        # Хешируем слово-вызов
        challenge_hash = hashlib.sha1(challenge_data.encode()).hexdigest()

        # Сохраняем оригинальные данные для проверки времени
        self.current_challenges[username] = {
            "data": challenge_data,
            "hash": challenge_hash,
            "created_at": datetime.now(),
        }

        return challenge_hash, "Слово-вызов создано"

    def verify_challenge_time(self, username):
        """Проверка срока действия слова-вызова"""
        if username not in self.current_challenges:
            return False

        challenge_data = self.current_challenges[username]
        time_diff = datetime.now() - challenge_data["created_at"]
        return time_diff < timedelta(seconds=5)  # Срок действия 5 секунд

    def verify_super_hash(self, username, super_hash):
        """Проверка супер-хеша"""
        try:
            # Проверяем, что слово-вызов создано для этого пользователя
            if username not in self.current_challenges:
                return False, "Сначала получите слово-вызов"

            # Получаем данные пользователя
            user = self.auth_system.get_user_by_username(username)
            if not user:
                return False, "Пользователь не найден"

            # Проверяем срок действия слова-вызова
            if not self.verify_challenge_time(username):
                # Удаляем просроченный вызов
                if username in self.current_challenges:
                    del self.current_challenges[username]
                return False, "Срок действия слова-вызова истек"

            # Получаем хеш пароля пользователя из базы
            stored_password_hash = user[2]

            # Получаем хеш слова-вызова
            challenge_hash = self.current_challenges[username]["hash"]

            # Вычисляем ожидаемый супер-хеш
            expected_super_hash = hashlib.sha1(
                (stored_password_hash + challenge_hash).encode()
            ).hexdigest()

            # Сравниваем хеши
            if super_hash == expected_super_hash:
                # Удаляем использованный вызов
                del self.current_challenges[username]
                return True, "Аутентификация успешна!"
            else:
                return False, "Неверный пароль"

        except Exception as e:
            print(f"Ошибка при проверке супер-хеша: {e}")
            return False, f"Ошибка аутентификации: {e}"

    def process_command(self, command):
        """Обработка команд от клиента"""
        try:
            parts = command.split("|")
            action = parts[0]

            if action == "REGISTER":
                username = parts[1]
                password = parts[2]
                success, message = self.auth_system.register_user(username, password)
                return f"REGISTER_RESULT|{success}|{message}"

            elif action == "GET_CHALLENGE":
                username = parts[1]
                challenge_hash, message = self.create_challenge_word(username)
                if challenge_hash:
                    return f"CHALLENGE_RESULT|SUCCESS|{challenge_hash}"
                else:
                    return f"CHALLENGE_RESULT|ERROR|{message}"

            elif action == "VERIFY_AUTH":
                username = parts[1]
                super_hash = parts[2]
                success, message = self.verify_super_hash(username, super_hash)
                return f"AUTH_RESULT|{success}|{message}"

            else:
                return "ERROR|Неизвестная команда"

        except Exception as e:
            return f"ERROR|Ошибка обработки команды: {e}"


def main():
    server = AuthServer()
    server.start_server()


if __name__ == "__main__":
    main()
