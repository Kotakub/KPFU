import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from collections import Counter
import numpy as np


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Шифр Виженера с индексом совпадений")
        self.root.geometry("700x700")

        self.lang_ranges = {
            "ru": [
                (1025, 1025),  # Ё
                (1040, 1071),  # Русские заглавные буквы (А-Я)
                (1072, 1103),  # Русские строчные буквы (а-я)
                (1105, 1105),  # ё
                (48, 57),  # Цифры 0-9
            ],
            "en": [
                (65, 90),  # A-Z
                (97, 122),  # a-z
                (48, 57),  # Цифры 0-9
            ],
        }
        # Частотные символы для разных языков
        self.frequent_chars = {
            "ru": "оеаинтсрвлкмдпуяыьгзбчйхжшюцщэфъ",
            "en": "etaoinshrdlcumwfgypbvkjxqz",
        }
        # Ожидаемые индексы совпадений для разных языков
        self.expected_ic = {"ru": 0.0553, "en": 0.065}

        self.current_ranges = self.lang_ranges["ru"]
        self.language_var = tk.StringVar(value="ru")
        self.alphabet_chars = []
        self.update_alphabet()
        self.setup_ui()

    # Интерфейс

    def setup_ui(self):
        """Настройка пользовательского интерфейса"""
        # Создаем фрейм для полей ввода
        input_frame = ttk.Frame(self.root, padding="10")
        input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # Выбор языка
        ttk.Label(input_frame, text="Выберите язык:").grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5)
        )
        self.combo_language = ttk.Combobox(
            input_frame,
            textvariable=self.language_var,
            values=["ru", "en"],
            state="readonly",
            width=10,
        )
        self.combo_language.grid(row=0, column=1, sticky=tk.W, pady=(0, 5))
        self.combo_language.bind("<<ComboboxSelected>>", self.change_language)

        # Кнопка загрузки файла
        ttk.Label(input_frame, text="Загрузить текст из файла:").grid(
            row=1, column=0, columnspan=2, sticky=tk.W, pady=(10, 5)
        )

        file_frame = ttk.Frame(input_frame)
        file_frame.grid(
            row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        self.file_path_var = tk.StringVar()
        ttk.Entry(
            file_frame, textvariable=self.file_path_var, width=30, state="readonly"
        ).grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        ttk.Button(file_frame, text="Выбрать файл", command=self.load_file).grid(
            row=0, column=1, sticky=tk.W
        )

        file_frame.columnconfigure(0, weight=1)

        ttk.Label(input_frame, text="Или введите текст вручную:").grid(
            row=3, column=0, columnspan=2, sticky=tk.W, pady=(10, 5)
        )
        self.entry_text = ttk.Entry(input_frame, width=40)
        self.entry_text.grid(
            row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        vcmd_text = (self.root.register(self.validate_text), "%P")
        self.entry_text.configure(validate="key", validatecommand=vcmd_text)
        self.setup_context_menu(self.entry_text)

        ttk.Label(input_frame, text="Ключ для шифра Виженера:").grid(
            row=5, column=0, columnspan=2, sticky=tk.W, pady=(10, 5)
        )
        self.entry_key = ttk.Entry(input_frame, width=20)
        self.entry_key.grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))

        vcmd_key = (self.root.register(self.validate_key), "%P")
        self.entry_key.configure(validate="key", validatecommand=vcmd_key)

        encrypt_button = ttk.Button(
            input_frame, text="Зашифровать", command=self.encrypt_data
        )
        encrypt_button.grid(row=7, column=0, columnspan=2, pady=(10, 20))

        output_frame = ttk.Frame(self.root, padding="10")
        output_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.S))

        ttk.Label(output_frame, text="Зашифрованный текст:").grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5)
        )
        self.output_encrypted = tk.Text(
            output_frame, height=3, width=60, state="disabled"
        )
        self.output_encrypted.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Фрейм для кнопок дешифрования
        decrypt_frame = ttk.Frame(output_frame)
        decrypt_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 10))

        # Кнопка дешифрования с ключом
        decrypt_button = ttk.Button(
            decrypt_frame,
            text="Дешифровать (с ключом)",
            command=self.decrypt_with_key,
        )
        decrypt_button.grid(row=0, column=0, padx=(0, 10))

        # Кнопка взлома индексом совпадений
        crack_button = ttk.Button(
            decrypt_frame,
            text="Взломать (индекс совпадений)",
            command=self.crack_vigenere,
        )
        crack_button.grid(row=0, column=1)

        ttk.Label(output_frame, text="Дешифрованный текст:").grid(
            row=3, column=0, sticky=tk.W, pady=(10, 5)
        )
        self.output_decrypted = tk.Text(
            output_frame, height=3, width=60, state="disabled"
        )
        self.output_decrypted.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        ttk.Label(output_frame, text="Предполагаемый ключ:").grid(
            row=5, column=0, sticky=tk.W, pady=(10, 5)
        )
        self.output_key_guess = tk.Text(
            output_frame, height=1, width=60, state="disabled"
        )
        self.output_key_guess.grid(row=6, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Настройка растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        input_frame.columnconfigure(1, weight=1)
        output_frame.columnconfigure(0, weight=1)
        decrypt_frame.columnconfigure(0, weight=1)
        decrypt_frame.columnconfigure(1, weight=1)

    def load_file(self):
        """Загрузка текста из файла"""
        file_path = filedialog.askopenfilename(
            title="Выберите текстовый файл",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")],
        )

        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as file:
                    content = file.read()

                # Фильтруем текст - оставляем только символы алфавита
                filtered_content = ""
                for char in content:
                    if char in self.alphabet_chars:
                        filtered_content += char

                self.file_path_var.set(file_path)
                self.entry_text.delete(0, tk.END)
                self.entry_text.insert(0, filtered_content)

                messagebox.showinfo("Успех", f"Файл загружен: {file_path}")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {str(e)}")

    # Валидация текста

    def validate_key(self, value):
        """Валидация поля ключа"""
        if value == "":
            return True

        for char in value:
            if char not in self.alphabet_chars:
                return False
        if len(value) > 20:
            return False
        return True

    def validate_text(self, value):
        """Валидация текстового поля"""
        if value == "":
            return True

        for char in value:
            if char not in self.alphabet_chars:
                return False
        return True

    # Алфавит и язык

    def change_language(self, event):
        """Изменение языка алфавита"""
        language = self.language_var.get()
        self.current_ranges = self.lang_ranges[language]
        self.update_alphabet()

        self.entry_text.delete(0, tk.END)
        self.entry_key.delete(0, tk.END)
        self.output_encrypted.delete(0, tk.END)
        self.output_decrypted.delete(0, tk.END)
        self.output_key_guess.delete(0, tk.END)
        self.file_path_var.set("")

        messagebox.showinfo(
            "Язык изменен",
            f"Установлен {language.upper()} алфавит. "
            f"Теперь можно вводить только символы этого алфавита.",
        )

    def is_text_char(self, char_code):
        """Проверяет, является ли символ частью алфавита"""
        char = chr(char_code)
        return char in self.alphabet_chars

    def calculate_alphabet_size(self):
        """Вычисляет общий размер алфавита для текущего языка"""
        total_size = 0
        for range_min, range_max in self.current_ranges:
            total_size += range_max - range_min + 1
        return total_size

    def update_alphabet(self):
        """Создает массив всех символов алфавита в порядке UTF-8 кодов"""
        self.alphabet_chars = []

        # Собираем все символы из всех диапазонов в порядке их кодов
        all_codes = []
        for range_min, range_max in self.current_ranges:
            for code in range(range_min, range_max + 1):
                all_codes.append(code)

        # Сортируем коды по возрастанию (естественный порядок UTF-8)
        all_codes.sort()

        # Преобразуем коды в символы
        self.alphabet_chars = [chr(code) for code in all_codes]
        self.alphabet_size = len(self.alphabet_chars)

    # Шифрование, Дешифрование и Взлом

    def vigenere_cipher(self, text, key, mode="encrypt"):
        """Шифр Виженера"""
        result = ""
        key_length = len(key)

        for i, char in enumerate(text):
            if char in self.alphabet_chars:
                text_index = self.alphabet_chars.index(char)
                key_char = key[i % key_length]
                key_index = self.alphabet_chars.index(key_char)

                if mode == "encrypt":
                    new_index = (text_index + key_index) % self.alphabet_size
                else:
                    new_index = (text_index - key_index) % self.alphabet_size

                result += self.alphabet_chars[new_index]

        return result

    def encrypt_data(self):
        """Шифрование текста"""
        input_text = self.entry_text.get()
        key_text = self.entry_key.get()

        if not input_text:
            messagebox.showerror("Ошибка", "Введите текст для шифрования!")
            return

        if not key_text:
            messagebox.showerror("Ошибка", "Введите ключ!")
            return

        encrypted_text = self.vigenere_cipher(input_text, key_text, "encrypt")
        self.set_output_encrypted(encrypted_text)

    def decrypt_with_key(self):
        """Дешифрование с использованием введенного ключа"""
        encrypted_text = self.get_output_encrypted()
        key_text = self.entry_key.get()

        if not encrypted_text:
            messagebox.showerror("Ошибка", "Нет зашифрованного текста для дешифровки!")
            return

        if not key_text:
            messagebox.showerror("Ошибка", "Введите ключ для дешифрования!")
            return

        decrypted_text = self.vigenere_cipher(encrypted_text, key_text, "decrypt")
        self.set_output_decrypted(decrypted_text)
        self.set_output_key_guess(f"Использован ключ: {key_text}")

    def crack_vigenere(self):
        """Взлом шифра Виженера методом индекса совпадений"""
        encrypted_text = self.get_output_encrypted()

        if not encrypted_text:
            messagebox.showerror("Ошибка", "Нет зашифрованного текста для взлома!")
            return

        # Находим длину ключа
        key_length = self.find_key_length(encrypted_text)

        # Находим ключ посимвольно
        key = self.find_key(encrypted_text, key_length)

        # Дешифруем
        decrypted_text = self.vigenere_cipher(encrypted_text, key, "decrypt")

        self.set_output_decrypted(decrypted_text)
        self.set_output_key_guess(f"{key} (длина: {len(key)})")

    def index_of_coincidence(self, text):
        """Вычисляет индекс совпадений для текста"""
        if len(text) <= 1:
            return 0

        text_chars = [char for char in text if char in self.alphabet_chars]
        n = len(text_chars)

        if n <= 1:
            return 0

        char_counts = Counter(text_chars)
        ic = sum(count * (count - 1) for count in char_counts.values()) / (n * (n - 1))
        return ic

    def find_key_length(self, text):
        """Находит длину ключа методом индекса совпадений"""
        max_key_length = 20  # Максимальная длина ключа
        best_length = 1
        best_ic_diff = float("inf")

        for key_len in range(1, max_key_length + 1):
            # Создаем группы символов для каждой позиции в ключе
            groups = ["" for _ in range(key_len)]
            for i, char in enumerate(text):
                if char in self.alphabet_chars:
                    groups[i % key_len] += char

            # Вычисляем средний IC для всех групп
            avg_ic = np.mean(
                [self.index_of_coincidence(group) for group in groups if len(group) > 1]
            )

            # Сравниваем с ожидаемым IC для языка
            expected = self.expected_ic[self.language_var.get()]
            ic_diff = abs(avg_ic - expected)

            if ic_diff < best_ic_diff:
                print(f"{key_len=}, {best_ic_diff=}")
                best_ic_diff = ic_diff
                best_length = key_len

        return best_length

    def find_key(self, text, key_length):
        """Находит ключ заданной длины методом частотного анализа"""
        key = ""

        # Для каждой позиции в ключе
        for i in range(key_length):
            # Извлекаем символы, зашифрованные с этим символом ключа
            group = ""
            for j in range(i, len(text), key_length):
                if text[j] in self.alphabet_chars:
                    group += text[j]

            # Находим сдвиг для этой группы (как в шифре Цезаря)
            if group:
                char_counts = Counter(group)
                most_common_char = char_counts.most_common(1)[0][0]
                most_common_index = self.alphabet_chars.index(most_common_char)

                # Ожидаемый самый частый символ для языка
                freq_char = self.frequent_chars[self.language_var.get()][0]
                freq_index = self.alphabet_chars.index(freq_char)

                # Вычисляем сдвиг
                shift = (most_common_index - freq_index) % self.alphabet_size
                key += self.alphabet_chars[shift]
            else:
                key += self.alphabet_chars[
                    0
                ]  # Если группа пустая, используем первый символ

        for i in range(1, len(key) + 1):
            part = key[:i]
            if key.count(part) * len(part) == len(key):
                return key[:i]

        return key

    # Управление интерфейсом

    def setup_context_menu(self, widget):
        """Создает контекстное меню для вставки текста"""
        context_menu = tk.Menu(widget, tearoff=0)
        context_menu.add_command(
            label="Вставить", command=lambda: self.paste_text(widget)
        )

        # Привязываем правый клик к показу меню
        widget.bind(
            "<Button-3>", lambda event: self.show_context_menu(event, context_menu)
        )

    def show_context_menu(self, event, menu):
        """Показывает контекстное меню"""
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def paste_text(self, widget):
        """Вставляет текст из буфера обмена с фильтрацией"""
        try:
            # Получаем текст из буфера обмена
            clipboard_text = self.root.clipboard_get()

            # Фильтруем текст - оставляем только символы алфавита
            filtered_text = ""
            for char in clipboard_text:
                if char in self.alphabet_chars:
                    filtered_text += char

            # Вставляем отфильтрованный текст
            widget.insert(tk.INSERT, filtered_text)
        except tk.TclError:
            # Если в буфере обмена нет текста
            pass

    def get_output_encrypted(self):
        self.output_encrypted.config(state="normal")
        text = self.output_encrypted.get(1.0, tk.END).strip()
        self.output_encrypted.config(state="disabled")
        return text

    def set_output_encrypted(self, text):
        self.output_encrypted.config(state="normal")
        self.output_encrypted.delete(1.0, tk.END)
        self.output_encrypted.insert(1.0, text)
        self.output_encrypted.config(state="disabled")

    def set_output_decrypted(self, text):
        self.output_decrypted.config(state="normal")
        self.output_decrypted.delete(1.0, tk.END)
        self.output_decrypted.insert(1.0, text)
        self.output_decrypted.config(state="disabled")

    def set_output_key_guess(self, text):
        self.output_key_guess.config(state="normal")
        self.output_key_guess.delete(1.0, tk.END)
        self.output_key_guess.insert(1.0, text)
        self.output_key_guess.config(state="disabled")


def main():
    root = tk.Tk()
    app = App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
