import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
import socket


class AuthClient:
    def __init__(self, host="localhost", port=12345):
        self.host = host
        self.port = port
        self.current_username = None

    def send_command(self, command):
        """Отправка команды на сервер и получение ответа"""
        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect((self.host, self.port))
            client_socket.send(command.encode("utf-8"))
            response = client_socket.recv(1024).decode("utf-8")
            client_socket.close()
            return response
        except Exception as e:
            return f"ERROR|Ошибка подключения: {e}"

    def register(self, username, password):
        """Регистрация пользователя"""
        command = f"REGISTER|{username}|{password}"
        return self.send_command(command)

    def get_challenge(self, username):
        """Получение слова-вызова"""
        command = f"GET_CHALLENGE|{username}"
        return self.send_command(command)

    def verify_auth(self, username, super_hash):
        """Проверка аутентификации"""
        command = f"VERIFY_AUTH|{username}|{super_hash}"
        return self.send_command(command)


class AuthApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Система аутентификации - Клиент")
        self.root.geometry("1280x720")

        self.auth_client = AuthClient()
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

        # Получаем слово-вызов от сервера
        response = self.auth_client.get_challenge(username)
        parts = response.split("|")

        self.challenge_info.config(state=tk.NORMAL)
        self.challenge_info.delete(1.0, tk.END)

        if parts[0] == "CHALLENGE_RESULT" and parts[1] == "SUCCESS":
            challenge_hash = parts[2]
            self.challenge_info.insert(
                tk.END, f"Слово-вызов получено, у вас 5 секунд на ввод пароля"
            )
            # Сохраняем хеш слова-вызова для вычисления супер-хеша
            self.current_challenge_hash = challenge_hash
        else:
            error_message = parts[2] if len(parts) > 2 else "Неизвестная ошибка"
            self.challenge_info.insert(
                tk.END,
                f"Ошибка: {error_message}\n\n"
                f"Пользователь '{username}' не найден.\n"
                f"Сначала зарегистрируйтесь",
            )

        self.challenge_info.config(state=tk.DISABLED)

    def hash_password(self, password):
        """Хеширование пароля с помощью SHA-1"""
        return hashlib.sha1(password.encode()).hexdigest()

    def calculate_super_hash(self):
        """Вычисление супер-хеша"""
        if not self.current_username:
            messagebox.showerror("Ошибка", "Сначала отправьте логин")
            return

        password = self.login_password.get()
        if not password:
            messagebox.showerror("Ошибка", "Введите пароль")
            return

        if not hasattr(self, "current_challenge_hash"):
            messagebox.showerror("Ошибка", "Сначала получите слово-вызов")
            return

        # Хешируем пароль
        password_hash = self.hash_password(password)

        # Вычисляем супер-хеш
        super_hash = hashlib.sha1(
            (password_hash + self.current_challenge_hash).encode()
        ).hexdigest()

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

        # Отправляем супер-хеш на сервер для проверки
        response = self.auth_client.verify_auth(self.current_username, super_hash)
        parts = response.split("|")

        self.login_result.delete(1.0, tk.END)
        if parts[0] == "AUTH_RESULT":
            success = parts[1] == "True"
            message = parts[2]
            self.login_result.insert(tk.END, f"{message}")
        else:
            self.login_result.insert(tk.END, f"Ошибка: {response}")

    def register_user(self):
        """Регистрация нового пользователя"""
        username = self.reg_username.get().strip()
        password = self.reg_password.get()

        if not username or not password:
            messagebox.showerror("Ошибка", "Заполните все поля")
            return

        # Отправляем запрос на регистрацию на сервер
        response = self.auth_client.register(username, password)
        parts = response.split("|")

        if parts[0] == "REGISTER_RESULT" and parts[1] == "True":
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
            error_message = parts[2] if len(parts) > 2 else "Неизвестная ошибка"
            messagebox.showerror("Ошибка", error_message)


def main():
    root = tk.Tk()
    app = AuthApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
