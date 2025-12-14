import socket
import threading
import hashlib
import sqlite3
import secrets
import random
import tkinter as tk
import math
import struct

from datetime import datetime, timedelta
from tkinter import ttk, messagebox, scrolledtext


class RSA:
    @staticmethod
    def is_prime(n, k=5):
        if n < 2:
            return False
        if n == 2 or n == 3:
            return True
        if n % 2 == 0:
            return False

        # n-1 = 2^s * d
        s = 0
        d = n - 1
        while d % 2 == 0:
            d //= 2
            s += 1

        # Проводим k тестов
        for _ in range(k):
            a = random.randrange(2, n - 2)
            x = pow(a, d, n)
            if x == 1 or x == n - 1:
                continue
            for _ in range(s - 1):
                x = pow(x, 2, n)
                if x == n - 1:
                    break
            else:
                return False
        return True

    @staticmethod
    def generate_prime(bits=256):
        while True:

            p = random.getrandbits(bits)
            p |= (1 << bits - 1) | 1

            if RSA.is_prime(p):
                return p

    @staticmethod
    def gcd(a, b):
        while b != 0:
            a, b = b, a % b
        return a

    @staticmethod
    def extended_gcd(a, b):
        if a == 0:
            return b, 0, 1
        gcd, x1, y1 = RSA.extended_gcd(b % a, a)
        x = y1 - (b // a) * x1
        y = x1
        return gcd, x, y

    @staticmethod
    def modinv(a, m):
        g, x, y = RSA.extended_gcd(a, m)
        if g != 1:
            raise Exception(f"Модульного обратного не существует для a={a}, m={m}")
        return x % m

    @staticmethod
    def generate_keys(bits=256):
        p = RSA.generate_prime(bits)
        q = RSA.generate_prime(bits)

        while q == p:
            q = RSA.generate_prime(bits)

        n = p * q

        phi = (p - 1) * (q - 1)

        e = n // 3

        while RSA.gcd(e, phi) != 1:
            e = random.randrange(2, phi)

        d = RSA.modinv(e, phi)

        return {"public_key": (e, n), "private_key": (d, n), "primes": (p, q)}


class SolovayStrassen:
    @staticmethod
    def jacobi_symbol(a, n):
        """Вычисление символа Якоби (a/n)"""
        if a == 0:
            return 0
        if a == 1:
            return 1

        result = 1

        # Обработка отрицательного a
        if a < 0:
            a = -a
            if n % 4 == 3:
                result = -result

        # Избавление от четных a
        while a % 2 == 0:
            if n % 8 == 3 or n % 8 == 5:
                result = -result
            a //= 2

        # Квадратичный закон взаимности
        if a % 4 == 3 and n % 4 == 3:
            result = -result

        # Рекурсивный вызов с заменой местами
        if a > 1:
            return result * SolovayStrassen.jacobi_symbol(n % a, a)

        return result

    @staticmethod
    def solovay_strassen(n, k=10):
        """
        Тест Соловея-Штрассена на простоту

        Параметры:
        n - число для проверки
        k - количество итераций (точность теста)

        Возвращает:
        True - если n вероятно простое
        False - если n составное
        """

        # Проверка тривиальных случаев
        if n < 2:
            return False
        if n == 2 or n == 3:
            return True
        if n % 2 == 0:
            return False

        for _ in range(k):
            # Выбираем случайное a в диапазоне [2, n-1]
            a = random.randint(2, n - 1)

            # Проверяем НОД(a, n) = 1
            if math.gcd(a, n) > 1:
                return False

            # Вычисляем символ Якоби
            jacobi = SolovayStrassen.jacobi_symbol(a, n)
            if jacobi == 0:
                return False

            # Вычисляем a^((n-1)/2) mod n
            power = pow(a, (n - 1) // 2, n)

            # Сравниваем символ Якоби с a^((n-1)/2) mod n
            jacobi_mod = jacobi % n

            # Если не выполняется условие теста
            if power != jacobi_mod:
                return False

        return True


class ConnectionKeys:
    """Класс для управления ключами соединения между клиентами"""

    def __init__(self, log_callback=None):
        self.log_callback = log_callback

        self.connection_public_key_e = None
        self.connection_public_key_n = None
        self.connection_private_key_d = None
        self.connection_rsa_keys = None

        # Словарь для хранения ключей по username (для поддержки множественных подключений)
        self.client_keys = {}
        self.dh_params_by_user = {}

    def log(self, message):
        if self.log_callback:
            self.log_callback(message)

    def generate_connection_keys(self, client_id=None):
        """Генерация RSA ключей для соединения с client2"""
        self.log("Генерация RSA ключей для соединения...")

        keys = RSA.generate_keys(bits=256)

        public_key_e = str(keys["public_key"][0])  # e
        public_key_n = str(keys["public_key"][1])  # n
        private_key_d = str(keys["private_key"][0])  # d

        # Сохраняем ключи
        key_data = {
            "public_key_e": public_key_e,
            "public_key_n": public_key_n,
            "private_key_d": private_key_d,
            "keys": keys,
        }

        if client_id:
            self.client_keys[client_id] = key_data

        self.connection_public_key_e = public_key_e
        self.connection_public_key_n = public_key_n
        self.connection_private_key_d = private_key_d
        self.connection_rsa_keys = keys

        self.log("RSA ключи для соединения сгенерированы:")
        self.log(f"  Открытый ключ e: {public_key_e[:10]}...")
        self.log(f"  Открытый ключ n: {public_key_n[:10]}...")
        self.log(f"  Закрытый ключ d: {private_key_d[:10]}...")

        return key_data

    def generate_dh_params(self, username):
        """Генерация параметров для Диффи-Хеллмана"""
        self.log("\n--- ГЕНЕРАЦИЯ ПАРАМЕТРОВ ДЛЯ ДИФФИ-ХЕЛЛМАНА ---")

        # Генерируем g (32 бита) - простое число
        self.log("Генерация g (32 бита) - простое число...")
        g = RSA.generate_prime(bits=32)
        self.log(f"  g сгенерирован: {g}")

        # Генерируем a (128 бит) - нечетное число
        self.log("Генерация a (128 бит) - нечетное число...")
        a = random.getrandbits(128)
        # Делаем число нечетным
        a |= 1
        self.log(f"  a сгенерирован: {a}")

        # Генерируем p (512 бит) - простое число
        self.log("Генерация p (512 бит) - простое число...")
        p = RSA.generate_prime(bits=512)
        self.log(f"  p сгенерирован (первые 20 цифр): {str(p)[:20]}...")

        # Вычисляем A = g^a mod p
        self.log("Вычисление A = g^a mod p...")
        A = pow(g, a, p)
        self.log(f"  A вычислен (первые 20 цифр): {str(A)[:20]}...")

        params = {"g": g, "a": a, "p": p, "A": A}

        self.log("Параметры Диффи-Хеллмана сгенерированы успешно")
        self.dh_params_by_user[username] = params
        return params

    def rsa_encrypt(self, data_str, d, n):
        """Шифрование с помощью RSA (используя закрытый ключ для подписи)"""
        # Преобразуем строку в число
        data_int = int.from_bytes(data_str.encode("utf-8"), "big")

        # Подписываем (шифруем закрытым ключом)
        encrypted = pow(data_int, int(d), int(n))

        return str(encrypted)

    def prepare_dh_data_for_client(self, client_id, dh_params):
        """Подготовка данных для отправки client2"""
        self.log("\n--- ПОДГОТОВКА ДАННЫХ ДЛЯ CLIENT2 ---")

        # Получаем ключи для этого клиента
        if client_id not in self.client_keys:
            self.generate_connection_keys(client_id)

        client_keys = self.client_keys[client_id]

        # Формируем строку для хеширования
        data_str = f"{dh_params['A']},{dh_params['g']},{dh_params['p']}"
        self.log(f"Данные для хеширования: {data_str[:50]}...")

        # Вычисляем H = sha1('A,g,p')
        H = hashlib.sha1(data_str.encode()).hexdigest()
        self.log(f"  H вычислен: {H}")

        # Вычисляем F = RSAd(A,g,p) - шифруем закрытым ключом
        F = self.rsa_encrypt(
            data_str, client_keys["private_key_d"], client_keys["public_key_n"]
        )
        self.log(f"  F вычислен (первые 30 символов): {F[:30]}...")

        # Формируем ответ
        response = {
            "H": H,
            "F": F,
            "public_key_e": client_keys["public_key_e"],
            "public_key_n": client_keys["public_key_n"],
        }

        self.log("Данные для client2 подготовлены")
        return response


class AuthSystem:
    def __init__(self, log_callback=None):
        self.log_callback = log_callback

    def log(self, message):
        if self.log_callback:
            self.log_callback(message)

    def get_connection(self):
        self.log("Создание соединения с базой данных...")
        conn = sqlite3.connect("auth_database.db", check_same_thread=False)
        self.log("Соединение с базой данных установлено")
        return conn

    def init_database(self, conn):
        self.log("Инициализация базы данных...")
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                public_key_e TEXT NOT NULL,
                public_key_n TEXT NOT NULL
            )
        """
        )
        conn.commit()
        self.log("База данных инициализирована")

    def hash_password(self, password):
        self.log(f"Хеширование пароля...")
        hashed = hashlib.sha1(password.encode()).hexdigest()
        self.log(f"Пароль хеширован: {hashed}")
        return hashed

    def generate_rsa_keys(self):
        """Генерация RSA ключей"""
        self.log("Генерация RSA ключей...")

        keys = RSA.generate_keys(bits=256)

        public_key_e = str(keys["public_key"][0])  # e
        public_key_n = str(keys["public_key"][1])  # n
        private_key_d = str(keys["private_key"][0])  # d
        prime_p = str(keys["primes"][0])  # p
        prime_q = str(keys["primes"][1])  # q

        self.log("RSA ключи сгенерированы:")
        self.log(f"  Простые числа: p={prime_p[:10]}..., q={prime_q[:10]}...")
        self.log(f"  Модуль n: {public_key_n[:10]}...")
        self.log(f"  Открытый ключ e: {public_key_e[:10]}...")
        self.log(f"  Закрытый ключ d: {private_key_d[:10]}...")

        return public_key_e, public_key_n, private_key_d

    def register_user(self, username, password):
        """Регистрация нового пользователя"""
        self.log(f"\n=== РЕГИСТРАЦИЯ ПОЛЬЗОВАТЕЛЯ {username} ===")
        conn = self.get_connection()
        try:
            self.init_database(conn)
            cursor = conn.cursor()

            # Хешируем пароль
            password_hash = self.hash_password(password)

            # Генерируем RSA ключи
            public_key_e, public_key_n, private_key_d = self.generate_rsa_keys()

            # Сохраняем пользователя в базу данных
            self.log("Сохранение пользователя в базу данных...")
            cursor.execute(
                """
                INSERT INTO users (username, password_hash, public_key_e, public_key_n)
                VALUES (?, ?, ?, ?)
            """,
                (
                    username,
                    password_hash,
                    public_key_e,
                    public_key_n,
                ),
            )

            conn.commit()
            self.log("Пользователь сохранен в базу данных")

            return True, "Регистрация успешна", f"private_key_d = {private_key_d}"
        except sqlite3.IntegrityError:
            self.log("Ошибка: Пользователь уже существует")
            return False, "Пользователь уже существует", None
        except Exception as e:
            error_msg = f"Ошибка при регистрации: {e}"
            self.log(f"{error_msg}")
            return False, error_msg, None
        finally:
            conn.close()
            self.log("Соединение с базой данных закрыто")

    def get_user_by_username(self, username):
        """Получение данных пользователя по имени"""
        self.log(f"Поиск пользователя '{username}' в базе данных...")
        conn = self.get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM users WHERE username = ?
            """,
                (username,),
            )
            user = cursor.fetchone()
            if user:
                self.log(f"Пользователь '{username}' найден")
                self.log(f"  ID: {user[0]}")
                self.log(f"  Хеш пароля: {user[2][:10]}...")
                self.log(f"  Открытый ключ e: {user[3]}")
                self.log(f"  Открытый ключ n: {user[4][:20]}...")
            else:
                self.log(f"Пользователь '{username}' не найден")
            return user
        finally:
            conn.close()


class AuthServer:
    def __init__(self, host="localhost", port=12345, log_callback=None):
        self.host = host
        self.port = port
        self.auth_system = AuthSystem(log_callback)
        self.connection_keys = ConnectionKeys(log_callback)
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.log_callback = log_callback

        self.current_challenges = {}
        self.authenticated_clients = {}

    def log(self, message):
        """Логирование сообщений"""
        if self.log_callback:
            self.log_callback(message)

    def start_server(self):
        """Запуск сервера"""
        try:
            self.log("Запуск сервера аутентификации...")
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            self.log(f"Сервер запущен на {self.host}:{self.port}")
            self.log("Ожидание подключений...")

            while True:
                client_socket, address = self.server_socket.accept()
                self.log(f"\n=== НОВОЕ ПОДКЛЮЧЕНИЕ ===")
                self.log(f"Клиент подключен: {address}")

                # Обрабатываем клиента в отдельном потоке
                client_thread = threading.Thread(
                    target=self.handle_client, args=(client_socket, address)
                )
                client_thread.daemon = True
                client_thread.start()

        except Exception as e:
            self.log(f"Ошибка сервера: {e}")
        finally:
            self.server_socket.close()

    def handle_client(self, client_socket, address):
        """Обработка клиентского соединения"""
        current_username = None  # Добавить переменную для отслеживания пользователя

        try:
            while True:
                # Получаем команду от клиента
                data = client_socket.recv(1024).decode("utf-8")
                if not data:
                    break

                self.log(f"Получена команда от {address}: {data}")

                # Сохраняем имя пользователя для команд VERIFY_AUTH
                parts = data.split("|")
                if len(parts) > 1:
                    if parts[0] == "VERIFY_AUTH":
                        current_username = parts[1]

                # Обрабатываем команду
                response = self.process_command(data)
                client_socket.send(response.encode("utf-8"))
                self.log(f"Отправлен ответ: {response[:100]}...")

                if parts[0] == "VERIFY_AUTH" and current_username:
                    response_parts = response.split("|")
                    if (
                        response_parts[0] == "AUTH_RESULT"
                        and response_parts[1] == "True"
                    ):
                        self.handle_successful_auth(
                            current_username, client_socket, address
                        )

        except Exception as e:
            self.log(f"Ошибка обработки клиента {address}: {e}")
        finally:
            if current_username and current_username in self.authenticated_clients:
                del self.authenticated_clients[current_username]
            client_socket.close()
            self.log(f"Клиент {address} отключен")

    def create_challenge_word(self, username):
        """Создание слова-вызова с временной меткой"""
        self.log(f"\n--- СОЗДАНИЕ СЛОВА-ВЫЗОВА ДЛЯ {username} ---")

        # Проверяем существование пользователя
        user = self.auth_system.get_user_by_username(username)
        if not user:
            self.log("Пользователь не найден")
            return None, "Пользователь не найден"

        # Всегда создаем новое слово-вызов при запросе
        self.log("Генерация нового слова-вызова...")
        challenge = secrets.token_hex(16)
        timestamp = datetime.now().isoformat()
        challenge_data = f"{challenge}:{timestamp}"
        self.log(f"Слово-вызов с временной меткой: {challenge_data}")

        # Хешируем слово-вызов
        challenge_hash = hashlib.sha1(challenge_data.encode()).hexdigest()
        self.log(f"Хеш слова-вызова: {challenge_hash}")

        # Сохраняем оригинальные данные для проверки времени
        self.current_challenges[username] = {
            "data": challenge_data,
            "hash": challenge_hash,
            "created_at": datetime.now(),
        }

        self.log("Слово-вызов создано и сохранено")
        return challenge_hash, "Слово-вызов создано"

    def verify_challenge_time(self, username):
        """Проверка срока действия слова-вызова"""
        self.log(f"Проверка срока действия слова-вызова для {username}...")

        if username not in self.current_challenges:
            self.log("Слово-вызов не найдено")
            return False

        challenge_data = self.current_challenges[username]
        time_diff = datetime.now() - challenge_data["created_at"]
        is_valid = time_diff < timedelta(seconds=5)

        if is_valid:
            self.log("Слово-вызов действительно (менее 5 секунд)")
        else:
            self.log("Слово-вызов просрочен (более 5 секунд)")

        return is_valid

    def verify_super_hash(self, username, super_hash):
        """Проверка супер-хеша"""
        self.log(f"\n--- ПРОВЕРКА СУПЕР-ХЕША ДЛЯ {username} ---")
        try:
            # Проверяем, что слово-вызов создано для этого пользователя
            if username not in self.current_challenges:
                self.log("Сначала получите слово-вызов")
                return False, "Сначала получите слово-вызов"

            # Получаем данные пользователя
            user = self.auth_system.get_user_by_username(username)
            if not user:
                self.log("Пользователь не найден")
                return False, "Пользователь не найден"

            # Проверяем срок действия слова-вызова
            if not self.verify_challenge_time(username):
                # Удаляем просроченный вызов
                if username in self.current_challenges:
                    del self.current_challenges[username]
                self.log("Срок действия слова-вызова истек")
                return (
                    False,
                    "Срок действия слова-вызова истек. Получите новое слово-вызов.",
                )

            # Получаем хеш пароля пользователя из базы
            stored_password_hash = user[2]
            self.log(f"Хеш пароля из базы: {stored_password_hash}")

            # Получаем хеш слова-вызова
            challenge_hash = self.current_challenges[username]["hash"]
            self.log(f"Хеш слова-вызова: {challenge_hash}")

            # Вычисляем ожидаемый супер-хеш
            self.log("Вычисление ожидаемого супер-хеша...")
            expected_super_hash = hashlib.sha1(
                (stored_password_hash + challenge_hash).encode()
            ).hexdigest()
            self.log(f"Ожидаемый супер-хеш: {expected_super_hash}")
            self.log(f"Полученный супер-хеш: {super_hash}")

            # Сравниваем хеши
            if super_hash == expected_super_hash:
                self.log("Супер-хеши совпадают!")
                # Удаляем использованный вызов
                del self.current_challenges[username]
                self.log("Слово-вызов удалено из памяти")
                return True, "Аутентификация успешна!", True
            else:
                self.log("Супер-хеши не совпадают!")
                return False, "Неверный пароль", False

        except Exception as e:
            error_msg = f"Ошибка при проверке супер-хеша: {e}"
            self.log(f"{error_msg}")
            return False, f"Ошибка аутентификации: {e}", False

    def process_command(self, command):
        """Обработка команд от клиента"""
        self.log(f"\n=== ОБРАБОТКА КОМАНДЫ ===")
        self.log(f"Команда: {command}")

        try:
            parts = command.split("|")
            action = parts[0]

            if action == "REGISTER":
                self.log("Тип команды: РЕГИСТРАЦИЯ")
                username = parts[1]
                password = parts[2]
                success, message, private_key = self.auth_system.register_user(
                    username, password
                )
                response = f"REGISTER_RESULT|{success}|{message}|{private_key}"
                self.log(f"Результат регистрации: {success} - {message}")
                return response

            elif action == "GET_CHALLENGE":
                self.log("Тип команды: ПОЛУЧЕНИЕ СЛОВА-ВЫЗОВА")
                username = parts[1]
                challenge_hash, message = self.create_challenge_word(username)
                if challenge_hash:
                    response = f"CHALLENGE_RESULT|SUCCESS|{challenge_hash}"
                    self.log("Успешный ответ на запрос слова-вызова")
                else:
                    response = f"CHALLENGE_RESULT|ERROR|{message}"
                    self.log(f"Ошибка при создании слова-вызова: {message}")
                return response

            elif action == "VERIFY_AUTH":
                self.log("Тип команды: ПРОВЕРКА АУТЕНТИФИКАЦИИ")
                username = parts[1]
                super_hash = parts[2]
                success, message, auth_success = self.verify_super_hash(
                    username, super_hash
                )
                response = f"AUTH_RESULT|{success}|{message}"
                self.log(f"Результат аутентификации: {success} - {message}")
                return response

            else:
                self.log(f"Неизвестная команда: {action}")
                return "ERROR|Неизвестная команда"

        except Exception as e:
            error_msg = f"Ошибка обработки команды: {e}"
            self.log(f"{error_msg}")
            return f"ERROR|{error_msg}"

    def handle_successful_auth(self, username, client_socket, address):
        """Обработка действий после успешной аутентификации"""
        self.log(f"\n=== ОБРАБОТКА УСПЕШНОЙ АУТЕНТИФИКАЦИИ ДЛЯ {username} ===")

        # Добавляем клиента в список авторизованных
        self.authenticated_clients[username] = {
            "socket": client_socket,
            "address": address,
            "timestamp": datetime.now(),
        }

        # Генерируем ключи для соединения с client2 (если еще не сгенерированы)
        if username not in self.connection_keys.client_keys:
            self.connection_keys.generate_connection_keys(username)

        # Генерируем параметры Диффи-Хеллмана
        self.log("Генерация параметров Диффи-Хеллмана...")
        dh_params = self.connection_keys.generate_dh_params(username)

        # Подготавливаем данные для client2
        dh_data = self.connection_keys.prepare_dh_data_for_client(username, dh_params)

        # Отправляем данные клиенту (дополнительная команда)
        response = f"DH_DATA|{dh_data['H']}|{dh_data['F']}|{dh_data['public_key_e']}|{dh_data['public_key_n']}"
        self.log(f"Отправка DH данных клиенту: {response[:100]}...")

        try:
            client_socket.send(response.encode("utf-8"))
            self.log("DH данные успешно отправлены клиенту")
        except Exception as e:
            self.log(f"Ошибка отправки DH данных: {e}")


class AuthServerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Сервер аутентификации - Клиент1")
        self.root.geometry("800x600")

        self.setup_ui()

        # Создаем сервер с callback для логирования
        self.auth_server = AuthServer(log_callback=self.log_message)

        # Запуск сервера в отдельном потоке
        self.server_thread = threading.Thread(target=self.auth_server.start_server)
        self.server_thread.daemon = True
        self.server_thread.start()

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        ttk.Label(
            main_frame,
            text="Сервер аутентификации - Клиент1",
            font=("Arial", 16, "bold"),
        ).pack(pady=10)

        # Фрейм для регистрации
        register_frame = ttk.LabelFrame(
            main_frame, text="Регистрация пользователя", padding="10"
        )
        register_frame.pack(fill=tk.X, pady=10)

        # Поле для логина
        ttk.Label(register_frame, text="Логин:").grid(
            row=0, column=0, sticky="w", pady=5
        )
        self.username_entry = ttk.Entry(register_frame, width=30)
        self.username_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=5)

        # Поле для пароля
        ttk.Label(register_frame, text="Пароль:").grid(
            row=1, column=0, sticky="w", pady=5
        )
        self.password_entry = ttk.Entry(register_frame, width=30, show="*")
        self.password_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=5)

        # Кнопка регистрации
        ttk.Button(
            register_frame, text="Зарегистрировать", command=self.register_user
        ).grid(row=2, column=0, columnspan=2, pady=10)

        register_frame.columnconfigure(1, weight=1)

        # Фрейм для вывода ключей
        key_frame = ttk.LabelFrame(
            main_frame, text="Сгенерированные ключи", padding="10"
        )
        key_frame.pack(fill=tk.X, pady=10)

        self.private_key_text = scrolledtext.ScrolledText(key_frame, height=8, width=70)
        self.private_key_text.pack(fill=tk.BOTH, expand=True)
        self.private_key_text.insert(
            tk.END,
            "Здесь будут отображены закрытый ключ и простые числа после регистрации",
        )
        self.private_key_text.config(state=tk.DISABLED)

        # Фрейм для логов сервера
        log_frame = ttk.LabelFrame(main_frame, text="Логи сервера", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=70)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        self.log_text.insert(tk.END, "=== СЕРВЕР АУТЕНТИФИКАЦИИ ЗАПУЩЕН ===\n")
        self.log_text.insert(tk.END, "Ожидание подключений и команд...\n\n")
        self.log_text.config(state=tk.DISABLED)

    def log_message(self, message):
        """Добавление сообщения в лог сервера"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"

        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"{log_entry}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update()  # Обновляем интерфейс

    def register_user(self):
        """Регистрация пользователя"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Ошибка", "Введите логин и пароль")
            return

        # Отправляем запрос на регистрацию
        command = f"REGISTER|{username}|{password}"
        response = self.auth_server.process_command(command)
        parts = response.split("|")

        if parts[0] == "REGISTER_RESULT" and parts[1] == "True":
            private_key = parts[3] if len(parts) > 3 else ""

            # Выводим закрытый ключ
            self.private_key_text.config(state=tk.NORMAL)
            self.private_key_text.delete(1.0, tk.END)
            self.private_key_text.insert(tk.END, private_key)
            self.private_key_text.config(state=tk.DISABLED)

            # Очищаем поля
            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)

            messagebox.showinfo("Успех", "Пользователь успешно зарегистрирован")
        else:
            error_message = parts[2] if len(parts) > 2 else "Неизвестная ошибка"
            messagebox.showerror("Ошибка", error_message)


def main():
    root = tk.Tk()
    app = AuthServerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
