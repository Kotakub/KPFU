import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
import sqlite3
import secrets
from datetime import datetime, timedelta
import rsa


class AuthSystem:
    def __init__(self):
        self.init_database()

    def init_database(self):
        """Инициализация базы данных"""
        self.conn = sqlite3.connect("auth_database.db")
        self.cursor = self.conn.cursor()

        # Создание таблицы пользователей
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                public_key TEXT NOT NULL,
                private_key TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )
        self.conn.commit()

    def hash_password(self, password):
        """Хеширование пароля с помощью SHA-1"""
        return hashlib.sha1(password.encode()).hexdigest()

    def generate_rsa_keys(self):
        """Генерация RSA ключей"""
        (pub_key, priv_key) = rsa.newkeys(512)

        # Сохраняем ключи в формате PEM
        pub_key_pem = pub_key.save_pkcs1().decode("utf-8")
        priv_key_pem = priv_key.save_pkcs1().decode("utf-8")

        return pub_key_pem, priv_key_pem

    def register_user(self, username, password):
        """Регистрация нового пользователя"""
        try:
            # Хешируем пароль
            password_hash = self.hash_password(password)

            # Генерируем RSA ключи
            public_key, private_key = self.generate_rsa_keys()

            # Сохраняем пользователя в базу данных
            self.cursor.execute(
                """
                INSERT INTO users (username, password_hash, public_key, private_key)
                VALUES (?, ?, ?, ?)
            """,
                (username, password_hash, public_key, private_key),
            )

            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False  # Пользователь уже существует
        except Exception as e:
            print(f"Ошибка при регистрации: {e}")
            return False

    def get_user_by_username(self, username):
        """Получение данных пользователя по имени"""
        self.cursor.execute(
            """
            SELECT * FROM users WHERE username = ?
        """,
            (username,),
        )
        return self.cursor.fetchone()

    def create_challenge_word(self, username):
        """Создание слова-вызова с временной меткой"""
        # Проверяем существование пользователя
        user = self.get_user_by_username(username)
        if not user:
            return None, "Пользователь не найден"

        challenge = secrets.token_hex(16)  # Случайная строка
        timestamp = datetime.now().isoformat()
        challenge_data = f"{challenge}:{timestamp}"

        # Хешируем слово-вызов
        challenge_hash = hashlib.sha1(challenge_data.encode()).hexdigest()

        # Сохраняем оригинальные данные для проверки времени
        self.current_challenge = {
            "data": challenge_data,
            "hash": challenge_hash,
            "created_at": datetime.now(),
            "username": username,
        }

        return challenge_hash, "Слово-вызов создано"

    def verify_challenge_time(self):
        """Проверка срока действия слова-вызова"""
        if not hasattr(self, "current_challenge"):
            return False

        time_diff = datetime.now() - self.current_challenge["created_at"]
        return time_diff < timedelta(seconds=5)  # Срок действия 5 минут

    def verify_super_hash(self, username, super_hash):
        """Проверка супер-хеша"""
        try:
            # Проверяем, что слово-вызов создано для этого пользователя
            if (
                not hasattr(self, "current_challenge")
                or self.current_challenge["username"] != username
            ):
                return False, "Сначала получите слово-вызов"

            # Получаем данные пользователя
            user = self.get_user_by_username(username)
            if not user:
                return False, "Пользователь не найден"

            # Проверяем срок действия слова-вызова
            if not self.verify_challenge_time():
                return False, "Срок действия слова-вызова истек"

            # Получаем хеш пароля пользователя из базы
            stored_password_hash = user[2]

            # Вычисляем ожидаемый супер-хеш
            expected_super_hash = hashlib.sha1(
                (stored_password_hash + self.current_challenge["hash"]).encode()
            ).hexdigest()

            # Сравниваем хеши
            if super_hash == expected_super_hash:
                return True, "Аутентификация успешна!"
            else:
                return False, "Неверный пароль"

        except Exception as e:
            print(f"Ошибка при проверке супер-хеша: {e}")
            return False, f"Ошибка аутентификации: {e}"


class AuthApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Система аутентификации")
        self.root.geometry("1280x720")

        self.auth_system = AuthSystem()
        self.current_username = None

        # Создаем notebook для переключения между вкладками
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Вкладка регистрации
        self.register_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.register_frame, text="Регистрация")
        self.setup_register_tab()

        # Вкладка авторизации
        self.login_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.login_frame, text="Авторизация")
        self.setup_login_tab()

    def setup_register_tab(self):
        """Настройка вкладки регистрации"""
        ttk.Label(
            self.register_frame,
            text="Регистрация нового пользователя",
            font=("Arial", 14, "bold"),
        ).pack(pady=15)

        # Фрейм для полей ввода
        input_frame = ttk.Frame(self.register_frame)
        input_frame.pack(pady=10, padx=20, fill="x")

        # Поле для логина
        ttk.Label(input_frame, text="Логин:").grid(row=0, column=0, sticky="w", pady=5)
        self.reg_username = ttk.Entry(input_frame, width=30)
        self.reg_username.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))

        # Поле для пароля
        ttk.Label(input_frame, text="Пароль:").grid(row=1, column=0, sticky="w", pady=5)
        self.reg_password = ttk.Entry(input_frame, width=30, show="*")
        self.reg_password.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))

        input_frame.columnconfigure(1, weight=1)

        # Кнопка регистрации
        ttk.Button(
            self.register_frame, text="Зарегистрироваться", command=self.register_user
        ).pack(pady=15)

        # Поле для вывода результата
        ttk.Label(self.register_frame, text="Результат:").pack(pady=(20, 5))
        self.reg_result = tk.Text(self.register_frame, height=8, width=50)
        self.reg_result.pack(pady=5, padx=20, fill="both", expand=True)

    def setup_login_tab(self):
        """Настройка вкладки авторизации"""
        ttk.Label(
            self.login_frame,
            text="Авторизация по схеме 'слово-вызов'",
            font=("Arial", 14, "bold"),
        ).pack(pady=15)

        # Шаг 1: Ввод логина
        step1_frame = ttk.LabelFrame(self.login_frame, text="Шаг 1: Отправка логина")
        step1_frame.pack(pady=10, padx=20, fill="x")

        ttk.Label(step1_frame, text="Логин:").grid(row=0, column=0, sticky="w", pady=5)
        self.login_username = ttk.Entry(step1_frame, width=30)
        self.login_username.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))

        ttk.Button(
            step1_frame, text="Отправить логин", command=self.send_username
        ).grid(row=0, column=2, padx=(10, 0))

        step1_frame.columnconfigure(1, weight=1)

        # Информация о слове-вызове
        self.challenge_info = tk.Text(step1_frame, height=3, width=50)
        self.challenge_info.grid(row=1, column=0, columnspan=3, sticky="ew", pady=5)
        self.challenge_info.insert(tk.END, "Отправьте логин для получения слова-вызова")
        self.challenge_info.config(state=tk.DISABLED)

        # Шаг 2: Ввод пароля и вычисление супер-хеша
        step2_frame = ttk.LabelFrame(
            self.login_frame, text="Шаг 2: Создание супер-хеша"
        )
        step2_frame.pack(pady=10, padx=20, fill="x")

        ttk.Label(step2_frame, text="Пароль:").grid(row=0, column=0, sticky="w", pady=5)
        self.login_password = ttk.Entry(step2_frame, width=30, show="*")
        self.login_password.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))

        ttk.Button(
            step2_frame, text="Вычислить супер-хеш", command=self.calculate_super_hash
        ).grid(row=0, column=2, padx=(10, 0))

        step2_frame.columnconfigure(1, weight=1)

        # Отображение супер-хеша
        self.super_hash_display = tk.Text(step2_frame, height=2, width=50)
        self.super_hash_display.grid(row=1, column=0, columnspan=3, sticky="ew", pady=5)
        self.super_hash_display.insert(
            tk.END, "Супер-хеш появится здесь после вычисления"
        )
        self.super_hash_display.config(state=tk.DISABLED)

        # Шаг 3: Отправка супер-хеша
        step3_frame = ttk.LabelFrame(
            self.login_frame, text="Шаг 3: Проверка авторизации"
        )
        step3_frame.pack(pady=10, padx=20, fill="x")

        ttk.Button(
            step3_frame,
            text="Отправить супер-хеш на проверку",
            command=self.verify_authentication,
        ).pack(pady=10)

        # Поле для вывода результата
        ttk.Label(self.login_frame, text="Результат авторизации:").pack(pady=(20, 5))
        self.login_result = tk.Text(self.login_frame, height=6, width=50)
        self.login_result.pack(pady=5, padx=20, fill="both", expand=True)

    def send_username(self):
        """Отправка логина и получение слова-вызова"""
        username = self.login_username.get().strip()

        if not username:
            messagebox.showerror("Ошибка", "Введите логин")
            return

        self.current_username = username

        # Получаем слово-вызов
        challenge_hash, message = self.auth_system.create_challenge_word(username)

        self.challenge_info.config(state=tk.NORMAL)
        self.challenge_info.delete(1.0, tk.END)

        if challenge_hash:
            self.challenge_info.insert(
                tk.END, f"Слово-вызов получено, у вас 5 секунд на ввод пароля"
            )
        else:
            self.challenge_info.insert(
                tk.END,
                f"{message}\n\n"
                f"Пользователь '{username}' не найден.\n"
                f"Сначала зарегестрируйтесь",
            )

        self.challenge_info.config(state=tk.DISABLED)

    def calculate_super_hash(self):
        """Вычисление супер-хеша"""
        if not self.current_username:
            messagebox.showerror("Ошибка", "Сначала отправьте логин")
            return

        password = self.login_password.get()
        if not password:
            messagebox.showerror("Ошибка", "Введите пароль")
            return

        # Хешируем пароль
        password_hash = self.auth_system.hash_password(password)

        # Получаем хеш слова-вызова
        if not hasattr(self.auth_system, "current_challenge"):
            messagebox.showerror("Ошибка", "Сначала получите слово-вызов")
            return

        challenge_hash = self.auth_system.current_challenge["hash"]

        # Вычисляем супер-хеш
        super_hash = hashlib.sha1((password_hash + challenge_hash).encode()).hexdigest()

        self.super_hash_display.config(state=tk.NORMAL)
        self.super_hash_display.delete(1.0, tk.END)
        self.super_hash_display.insert(tk.END, super_hash)
        self.super_hash_display.config(state=tk.DISABLED)

        self.login_result.delete(1.0, tk.END)
        self.login_result.insert(tk.END, f"Супер-хеш вычислен")

    def verify_authentication(self):
        """Проверка супер-хеша"""
        if not self.current_username:
            messagebox.showerror("Ошибка", "Сначала выполните шаг 1")
            return

        # Получаем супер-хеш из поля
        self.super_hash_display.config(state=tk.NORMAL)
        super_hash = self.super_hash_display.get(1.0, tk.END).strip()
        self.super_hash_display.config(state=tk.DISABLED)

        if not super_hash or super_hash == "Супер-хеш появится здесь после вычисления":
            messagebox.showerror("Ошибка", "Сначала вычислите супер-хеш")
            return

        success, message = self.auth_system.verify_super_hash(
            self.current_username, super_hash
        )

        self.login_result.delete(1.0, tk.END)
        self.login_result.insert(tk.END, f"{message}")

    def register_user(self):
        """Регистрация нового пользователя"""
        username = self.reg_username.get().strip()
        password = self.reg_password.get()

        if not username or not password:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return

        if self.auth_system.register_user(username, password):
            self.reg_result.delete(1.0, tk.END)
            self.reg_result.insert(
                tk.END,
                f"Пользователь '{username}' успешно зарегистрирован!\n\n"
                f"Детали:\n"
                f"• Логин: {username}\n"
                f"• Пароль: {password} (хеширован SHA-1)",
            )
            # Очищаем поля после успешной регистрации
            self.reg_username.delete(0, tk.END)
            self.reg_password.delete(0, tk.END)
        else:
            messagebox.showerror(
                "Ошибка", "Пользователь с таким логином уже существует"
            )


def main():
    root = tk.Tk()
    app = AuthApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
