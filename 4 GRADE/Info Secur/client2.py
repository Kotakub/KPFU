import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import hashlib
import socket
import time
import timeit


class AuthClient:
    def __init__(self, host="localhost", port=12345):
        self.host = host
        self.port = port
        self.current_username = None
        self.user_private_key = None
        self.client_socket = None
        self.connected = False

    def connect(self):
        """Установка соединения при запуске клиента"""
        try:
            if not self.connected:
                self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.client_socket.connect((self.host, self.port))
                self.connected = True
                return True, "Соединение установлено"
            return True, "Соединение уже установлено"
        except Exception as e:
            return False, f"Ошибка подключения: {e}"

    def disconnect(self):
        """Закрытие соединения"""
        if self.client_socket:
            self.client_socket.close()
            self.client_socket = None
            self.connected = False

    def send_command(self, command):
        """Отправка команды на сервер через постоянное соединение"""
        if not self.connected:
            return "ERROR|Соединение не установлено"

        try:
            self.client_socket.send(command.encode("utf-8"))
            response = self.client_socket.recv(1024).decode("utf-8")
            return response
        except Exception as e:
            return f"ERROR|Ошибка отправки команды: {e}"

    def get_challenge(self, username):
        """Получение слова-вызова"""
        command = f"GET_CHALLENGE|{username}"
        return self.send_command(command)

    def verify_auth(self, username, super_hash):
        """Проверка аутентификации"""
        command = f"VERIFY_AUTH|{username}|{super_hash}"
        return self.send_command(command)


class AuthClientApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Клиент аутентификации - Клиент2")
        self.root.geometry("800x600")

        self.auth_client = AuthClient()
        self.current_username = None

        self.setup_ui()
        self.connect_to_server()

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок и статус соединения
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=10)

        ttk.Label(
            header_frame, text="Клиент аутентификации", font=("Arial", 16, "bold")
        ).pack(side=tk.LEFT)

        self.connection_status = ttk.Label(header_frame, text="", font=("Arial", 10))
        self.connection_status.pack(side=tk.RIGHT, padx=10)

        # Фрейм для статуса соединения
        status_frame = ttk.LabelFrame(
            main_frame, text="Статус соединения", padding="10"
        )
        status_frame.pack(fill=tk.X, pady=5)

        self.status_label = ttk.Label(status_frame, text="Проверка соединения...")
        self.status_label.pack()

        ttk.Button(status_frame, text="Переподключиться", command=self.reconnect).pack(
            pady=5
        )

        # Фрейм для ввода данных
        input_frame = ttk.LabelFrame(
            main_frame, text="Данные для авторизации", padding="10"
        )
        input_frame.pack(fill=tk.X, pady=10)

        # Поле для логина
        ttk.Label(input_frame, text="Логин:").grid(row=0, column=0, sticky="w", pady=5)
        self.username_entry = ttk.Entry(input_frame, width=30)
        self.username_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=5)

        # Поле для пароля
        ttk.Label(input_frame, text="Пароль:").grid(row=1, column=0, sticky="w", pady=5)
        self.password_entry = ttk.Entry(input_frame, width=30, show="*")
        self.password_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=5)

        # Поле для закрытого ключа
        ttk.Label(input_frame, text="Закрытый ключ (d):").grid(
            row=2, column=0, sticky="w", pady=5
        )
        self.private_key_entry = scrolledtext.ScrolledText(
            input_frame, height=4, width=50
        )
        self.private_key_entry.grid(row=2, column=1, sticky="ew", pady=5, padx=5)
        self.private_key_entry.insert(tk.END, "")

        # Кнопка для сохранения ключа
        ttk.Button(
            input_frame, text="Сохранить ключ", command=self.save_private_key
        ).grid(row=3, column=1, sticky="e", pady=5)

        input_frame.columnconfigure(1, weight=1)

        # Фрейм для информации о сохраненном ключе
        key_info_frame = ttk.LabelFrame(
            main_frame, text="Сохраненный закрытый ключ", padding="10"
        )
        key_info_frame.pack(fill=tk.X, pady=10)

        self.saved_key_label = ttk.Label(
            key_info_frame, text="Ключ не сохранен", foreground="red"
        )
        self.saved_key_label.pack()

        # Кнопка авторизации
        ttk.Button(main_frame, text="Авторизоваться", command=self.authenticate).pack(
            pady=10
        )

        # Фрейм для вывода информации
        info_frame = ttk.LabelFrame(main_frame, text="Лог авторизации", padding="10")
        info_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.info_text = scrolledtext.ScrolledText(info_frame, height=15, width=70)
        self.info_text.pack(fill=tk.BOTH, expand=True)
        self.info_text.config(state=tk.DISABLED)

        # Обработка закрытия окна
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def connect_to_server(self):
        """Установка соединения с сервером"""
        self.log_message("Попытка подключения к серверу...")
        success, message = self.auth_client.connect()

        if success:
            self.status_label.config(
                text="  Соединение установлено", foreground="green"
            )
            self.connection_status.config(text="  Подключено", foreground="green")
            self.log_message(f"Успешно: {message}")
        else:
            self.status_label.config(text="  Ошибка подключения", foreground="red")
            self.connection_status.config(text="  Отключено", foreground="red")
            self.log_message(f"Ошибка: {message}")

        return success

    def reconnect(self):
        """Переподключение к серверу"""
        self.log_message("\n--- ПЕРЕПОДКЛЮЧЕНИЕ ---")
        # Закрываем старое соединение
        self.auth_client.disconnect()
        # Устанавливаем новое
        self.connect_to_server()

    def hash_password(self, password):
        """Хеширование пароля с помощью SHA-1"""
        return hashlib.sha1(password.encode()).hexdigest()

    def log_message(self, message):
        """Добавление сообщения в лог"""
        self.info_text.config(state=tk.NORMAL)
        self.info_text.insert(tk.END, f"{message}\n")
        self.info_text.see(tk.END)
        self.info_text.config(state=tk.DISABLED)
        self.root.update()

    def save_private_key(self):
        """Сохранение закрытого ключа в переменную"""
        private_key = self.private_key_entry.get(1.0, tk.END).strip()

        if not private_key or private_key == "Введите закрытый ключ (d) здесь":
            messagebox.showerror("Ошибка", "Введите закрытый ключ для сохранения")
            return

        # Сохраняем закрытый ключ в переменную клиента
        self.auth_client.user_private_key = private_key
        self.saved_key_label.config(
            text=f"Ключ сохранен: {private_key[:30]}...", foreground="green"
        )
        self.log_message(f"Закрытый ключ сохранен: {private_key[:30]}...")

    def authenticate(self):
        """Полная процедура авторизации одной кнопкой"""
        # Проверяем соединение
        if not self.auth_client.connected:
            messagebox.showerror(
                "Ошибка", "Соединение не установлено. Переподключитесь."
            )
            return

        # Получаем данные из полей ввода
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        # Проверяем введенные данные
        if not username:
            messagebox.showerror("Ошибка", "Введите логин")
            return

        if not password:
            messagebox.showerror("Ошибка", "Введите пароль")
            return

        # Проверяем, сохранен ли закрытый ключ
        if not self.auth_client.user_private_key:
            messagebox.showerror("Ошибка", "Сначала сохраните закрытый ключ")
            return

        self.current_username = username

        # Очищаем лог и начинаем процесс авторизации
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete(1.0, tk.END)
        self.info_text.config(state=tk.DISABLED)

        self.log_message("=== НАЧАЛО АВТОРИЗАЦИИ ===")
        self.log_message(f"Пользователь: {username}")
        self.log_message(
            f"Используется закрытый ключ: {self.auth_client.user_private_key[:30]}..."
        )
        self.log_message(
            f"Статус соединения: {'Подключено' if self.auth_client.connected else 'Отключено'}"
        )

        try:
            # ШАГ 1: Получение слова-вызова
            self.log_message("\n--- Получение слова-вызова ---")
            self.log_message("Отправка запроса на сервер...")

            response = self.auth_client.get_challenge(username)
            parts = response.split("|")

            if parts[0] == "CHALLENGE_RESULT" and parts[1] == "SUCCESS":
                challenge_hash = parts[2]
                self.log_message(f"  Слово-вызов получено: {challenge_hash}")

                # Сохраняем хеш слова-вызова
                self.current_challenge_hash = challenge_hash

                # ШАГ 2: Создание супер-хеша
                self.log_message("\n--- Создание супер-хеша ---")
                self.log_message("Хеширование пароля...")

                # Хешируем пароль
                password_hash = self.hash_password(password)
                self.log_message(f"  Хеш пароля: {password_hash}")

                # Вычисляем супер-хеш
                self.log_message("Вычисление супер-хеша...")
                super_hash = hashlib.sha1(
                    (password_hash + self.current_challenge_hash).encode()
                ).hexdigest()

                self.log_message(f"  Супер-хеш вычислен: {super_hash}")

                # ШАГ 3: Отправка супер-хеша
                self.log_message("\n--- Отправка супер-хеша ---")
                self.log_message("Отправка супер-хеша на сервер...")

                # time.sleep(6)

                response = self.auth_client.verify_auth(username, super_hash)
                parts = response.split("|")

                # ШАГ 4: Получение ответа от Клиента1
                self.log_message("\n--- Получение ответа от сервера ---")

                if parts[0] == "AUTH_RESULT":
                    success = parts[1] == "True"
                    message = parts[2]

                    if success:
                        self.log_message(f"УСПЕХ: {message}")
                        self.log_message(
                            f"Сохраненный закрытый ключ: {self.auth_client.user_private_key[:30]}..."
                        )
                        self.log_message("\n=== АВТОРИЗАЦИЯ УСПЕШНО ЗАВЕРШЕНА ===")
                        messagebox.showinfo("Успех", "Авторизация прошла успешно!")
                    else:
                        if "Срок действия слова-вызова истек" in message:
                            self.log_message(f"Слово-вызов просрочен: {message}")
                            self.authenticate()
                            return
                        else:
                            self.log_message(f"ОШИБКА: {message}")
                        self.log_message("\n=== АВТОРИЗАЦИЯ НЕ УДАЛАСЬ ===")
                        messagebox.showerror(
                            "Ошибка", f"Авторизация не удалась: {message}"
                        )

            else:
                error_message = parts[2] if len(parts) > 2 else "Неизвестная ошибка"
                self.log_message(f"Ошибка получения слова-вызова: {error_message}")
                self.log_message("\n=== АВТОРИЗАЦИЯ НЕ УДАЛАСЬ ===")
                messagebox.showerror("Ошибка", f"{error_message}")

        except Exception as e:
            error_msg = f"Ошибка во время авторизации: {str(e)}"
            self.log_message(f"{error_msg}")
            self.log_message("\n=== АВТОРИЗАЦИЯ НЕ УДАЛАСЬ ===")
            messagebox.showerror("Ошибка", error_msg)

    def on_closing(self):
        """Обработка закрытия окна"""
        if self.auth_client.connected:
            self.auth_client.disconnect()
            self.log_message("Соединение закрыто")
        self.root.destroy()


def main():
    root = tk.Tk()
    app = AuthClientApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
