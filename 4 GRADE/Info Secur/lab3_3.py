import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from collections import Counter
import numpy as np
import random


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Лабораторная 3")
        self.root.geometry("800x950")

        self.lang_ranges = {
            "ru": [
                (1040, 1071),  # Русские заглавные буквы (А-Я)
                (1025, 1025),  # Ё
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

        # Бинарный вид исходного текста
        ttk.Label(input_frame, text="Бинарный вид исходного текста:").grid(
            row=5, column=0, columnspan=2, sticky=tk.W, pady=(10, 5)
        )
        self.binary_text_output = tk.Text(
            input_frame, height=2, width=60, state="disabled"
        )
        self.binary_text_output.grid(
            row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        # Фрейм для генерации ключа и итерационного вектора
        # key_frame = ttk.Frame(input_frame)
        # key_frame.grid(row=7, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 5))

        # ttk.Label(key_frame, text="Ключ (1 символ):").grid(row=0, column=0, sticky=tk.W)
        # ttk.Button(
        #     key_frame, text="Сгенерировать ключ", command=self.generate_key
        # ).grid(row=0, column=1, padx=(10, 0))

        # key_frame.columnconfigure(0, weight=1)

        self.entry_key = ttk.Entry(input_frame, width=5)
        self.entry_key.grid(row=8, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))

        vcmd_key = (self.root.register(self.validate_key), "%P")
        self.entry_key.configure(validate="key", validatecommand=vcmd_key)

        # Бинарный вид ключа
        ttk.Label(input_frame, text="Бинарный вид ключа:").grid(
            row=9, column=0, columnspan=2, sticky=tk.W, pady=(10, 5)
        )
        self.binary_key_output = tk.Text(
            input_frame, height=2, width=60, state="disabled"
        )
        self.binary_key_output.grid(
            row=10, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        # Фрейм для генерации итерационного вектора
        iv_frame = ttk.Frame(input_frame)
        iv_frame.grid(row=11, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 5))

        # ttk.Label(iv_frame, text="Итерационный вектор (1 символ):").grid(
        #     row=0, column=0, sticky=tk.W
        # )
        ttk.Button(iv_frame, text="Сгенерировать IV", command=self.generate_iv).grid(
            row=0, column=1, padx=(10, 0)
        )

        iv_frame.columnconfigure(0, weight=1)

        self.entry_iv = ttk.Entry(input_frame, width=5)
        self.entry_iv.grid(row=12, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))

        vcmd_iv = (self.root.register(self.validate_iv), "%P")
        self.entry_iv.configure(validate="key", validatecommand=vcmd_iv)

        # Бинарный вид итерационного вектора
        ttk.Label(input_frame, text="Бинарный вид итерационного вектора:").grid(
            row=13, column=0, columnspan=2, sticky=tk.W, pady=(10, 5)
        )
        self.binary_iv_output = tk.Text(
            input_frame, height=2, width=60, state="disabled"
        )
        self.binary_iv_output.grid(
            row=14, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        # Кнопка шифрования
        encrypt_button = ttk.Button(
            input_frame, text="Зашифровать", command=self.encrypt_data
        )
        encrypt_button.grid(row=15, column=0, columnspan=2, pady=(10, 20))

        output_frame = ttk.Frame(self.root, padding="10")
        output_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.S))

        # Бинарный вид зашифрованного текста
        ttk.Label(output_frame, text="Бинарный вид зашифрованного текста:").grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5)
        )
        self.binary_encrypted_output = tk.Text(
            output_frame, height=2, width=60, state="disabled"
        )
        self.binary_encrypted_output.grid(
            row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        # Фрейм для кнопок дешифрования
        decrypt_frame = ttk.Frame(output_frame)
        decrypt_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 10))

        # Кнопка дешифрования с ключом
        decrypt_button = ttk.Button(
            decrypt_frame,
            text="Расшифровать",
            command=self.decrypt_with_key,
        )
        decrypt_button.grid(row=0, column=0, padx=(0, 10))

        # Бинарный вид расшифрованного текста
        ttk.Label(output_frame, text="Бинарный вид расшифрованного текста:").grid(
            row=3, column=0, sticky=tk.W, pady=(10, 5)
        )
        self.binary_decrypted_output = tk.Text(
            output_frame, height=2, width=60, state="disabled"
        )
        self.binary_decrypted_output.grid(
            row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        # Обычный вид расшифрованного текста
        ttk.Label(output_frame, text="Расшифрованный текст:").grid(
            row=5, column=0, sticky=tk.W, pady=(10, 5)
        )
        self.output_decrypted = tk.Text(
            output_frame, height=3, width=60, state="disabled"
        )
        self.output_decrypted.grid(row=6, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Настройка растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        input_frame.columnconfigure(1, weight=1)
        output_frame.columnconfigure(0, weight=1)
        decrypt_frame.columnconfigure(0, weight=1)

        # Привязка событий для обновления бинарного представления
        self.entry_text.bind("<KeyRelease>", self.update_binary_text)
        self.entry_key.bind("<KeyRelease>", self.update_binary_key)
        self.entry_iv.bind("<KeyRelease>", self.update_binary_iv)

    def generate_key(self):
        """Генерация случайного ключа длиной 1 символ"""
        key = random.choice(self.alphabet_chars)
        self.entry_key.delete(0, tk.END)
        self.entry_key.insert(0, key)
        self.update_binary_key()

    def generate_iv(self):
        bits_per_char = self.calculate_required_bits()
        max_index = len(self.alphabet_chars)

        ones = bits_per_char // 2
        zeros = bits_per_char // 2
        binary_iv = "0" * zeros + "1" * ones + f"{random.randint(0, 1)}"
        while True:
            binary_list = list(binary_iv)
            random.shuffle(binary_list)
            binary_iv = "".join(binary_list)

            if int(binary_iv, 2) < max_index:
                break

        iv = self.alphabet_chars[int(binary_iv, 2)]
        self.entry_iv.delete(0, tk.END)
        self.entry_iv.insert(0, iv)
        self.update_binary_iv()

    def calculate_required_bits(self):
        """Вычисляет необходимое количество бит для кодирования алфавита"""
        alphabet_size = len(self.alphabet_chars)
        # Находим минимальное количество бит, достаточное для кодирования всех символов
        bits = 1
        while (2**bits) < alphabet_size:
            bits += 1
        return bits

    def text_to_binary(self, text):
        """Преобразует текст в бинарное представление (индексы символов в алфавите)"""
        if not text:
            return ""

        # Вычисляем необходимое количество бит для текущего алфавита
        bits_per_char = self.calculate_required_bits()

        binary_string = ""
        for char in text:
            if char in self.alphabet_chars:
                # Получаем индекс символа в алфавите (от 0 до размера_алфавита-1)
                char_index = self.alphabet_chars.index(char)
                # Преобразуем индекс в двоичный формат с нужным количеством бит
                binary_char = format(char_index, f"0{bits_per_char}b")
                binary_string += binary_char
        return binary_string.strip()

    def binary_to_text(self, binary_string):
        """Преобразует бинарное представление обратно в текст"""
        if not binary_string:
            return ""

        bits_per_char = self.calculate_required_bits()
        text = ""

        for i in range(0, len(binary_string), bits_per_char):
            binary_char = binary_string[i : i + bits_per_char]
            if len(binary_char) == bits_per_char:
                char_index = int(binary_char, 2)
                if char_index < len(self.alphabet_chars):
                    text += self.alphabet_chars[char_index]

        return text

    def update_binary_text(self, event=None):
        """Обновляет бинарное представление исходного текста"""
        text = self.entry_text.get()
        binary_text = self.text_to_binary(text)

        self.binary_text_output.config(state="normal")
        self.binary_text_output.delete(1.0, tk.END)
        self.binary_text_output.insert(1.0, binary_text)
        self.binary_text_output.config(state="disabled")

    def update_binary_key(self, event=None):
        """Обновляет бинарное представление ключа"""
        key = self.entry_key.get()
        binary_key = self.text_to_binary(key)

        self.binary_key_output.config(state="normal")
        self.binary_key_output.delete(1.0, tk.END)
        self.binary_key_output.insert(1.0, binary_key)
        self.binary_key_output.config(state="disabled")

    def update_binary_iv(self, event=None):
        """Обновляет бинарное представление итерационного вектора"""
        iv = self.entry_iv.get()
        binary_iv = self.text_to_binary(iv)

        self.binary_iv_output.config(state="normal")
        self.binary_iv_output.delete(1.0, tk.END)
        self.binary_iv_output.insert(1.0, binary_iv)
        self.binary_iv_output.config(state="disabled")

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

                # Обновляем бинарное представление
                self.update_binary_text()

                messagebox.showinfo("Успех", f"Файл загружен: {file_path}")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {str(e)}")

    # Валидация текста

    def validate_key(self, value):
        """Валидация поля ключа"""
        if value == "":
            return True

        if len(value) > 1:
            return False

        for char in value:
            if char not in self.alphabet_chars:
                return False
        return True

    def validate_iv(self, value):
        """Валидация поля итерационного вектора"""
        if value == "":
            return True

        if len(value) > 1:
            return False

        for char in value:
            if char not in self.alphabet_chars:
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
        self.entry_iv.delete(0, tk.END)

        # Очищаем все текстовые поля
        self.output_decrypted.config(state="normal")
        self.output_decrypted.delete(1.0, tk.END)
        self.output_decrypted.config(state="disabled")

        self.binary_text_output.config(state="normal")
        self.binary_text_output.delete(1.0, tk.END)
        self.binary_text_output.config(state="disabled")

        self.binary_key_output.config(state="normal")
        self.binary_key_output.delete(1.0, tk.END)
        self.binary_key_output.config(state="disabled")

        self.binary_iv_output.config(state="normal")
        self.binary_iv_output.delete(1.0, tk.END)
        self.binary_iv_output.config(state="disabled")

        self.binary_encrypted_output.config(state="normal")
        self.binary_encrypted_output.delete(1.0, tk.END)
        self.binary_encrypted_output.config(state="disabled")

        self.binary_decrypted_output.config(state="normal")
        self.binary_decrypted_output.delete(1.0, tk.END)
        self.binary_decrypted_output.config(state="disabled")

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

    # Шифрование, Дешифрование

    def encrypt_data(self):
        """Шифрование текста с помощью XOR на бинарном уровне с использованием IV"""
        input_text = self.entry_text.get()
        key_text = self.entry_key.get()
        iv_text = self.entry_iv.get()

        if not input_text:
            messagebox.showerror("Ошибка", "Введите текст для шифрования!")
            return

        if not key_text:
            messagebox.showerror("Ошибка", "Введите ключ!")
            return

        if not iv_text:
            messagebox.showerror("Ошибка", "Введите итерационный вектор!")
            return

        # Получаем бинарные представления
        binary_text = self.text_to_binary(input_text)
        binary_key = self.text_to_binary(key_text)
        binary_iv = self.text_to_binary(iv_text)

        # Выполняем XOR на бинарном уровне с использованием IV
        encrypted_binary = self.binary_cbc_encrypt(binary_text, binary_key, binary_iv)

        # Выводим только бинарный вид зашифрованного текста
        self.binary_encrypted_output.config(state="normal")
        self.binary_encrypted_output.delete(1.0, tk.END)
        self.binary_encrypted_output.insert(1.0, encrypted_binary)
        self.binary_encrypted_output.config(state="disabled")

    def decrypt_with_key(self):
        """Дешифрование с использованием XOR на бинарном уровне с использованием IV"""
        # Получаем зашифрованный текст из бинарного представления
        self.binary_encrypted_output.config(state="normal")
        encrypted_binary = self.binary_encrypted_output.get(1.0, tk.END).strip()
        self.binary_encrypted_output.config(state="disabled")

        if not encrypted_binary:
            messagebox.showerror("Ошибка", "Нет зашифрованного текста для дешифровки!")
            return

        key_text = self.entry_key.get()
        iv_text = self.entry_iv.get()

        if not key_text:
            messagebox.showerror("Ошибка", "Введите ключ для дешифрования!")
            return

        if not iv_text:
            messagebox.showerror(
                "Ошибка", "Введите итерационный вектор для дешифрования!"
            )
            return

        # Получаем бинарные представления ключа и IV
        binary_key = self.text_to_binary(key_text)
        binary_iv = self.text_to_binary(iv_text)

        # Выполняем дешифрование в режиме CBC
        decrypted_binary = self.binary_cbc_decrypt(
            encrypted_binary, binary_key, binary_iv
        )

        # Преобразуем бинарный вид обратно в текст
        decrypted_text = self.binary_to_text(decrypted_binary)

        # Выводим бинарный вид расшифрованного текста
        self.binary_decrypted_output.config(state="normal")
        self.binary_decrypted_output.delete(1.0, tk.END)
        self.binary_decrypted_output.insert(1.0, decrypted_binary)
        self.binary_decrypted_output.config(state="disabled")

        # Выводим обычный текст
        self.set_output_decrypted(decrypted_text)

    def binary_cbc_encrypt(self, data_binary, key_binary, iv_binary):
        """Шифрование в режиме CBC: сначала XOR ключа и IV, потом по блокам"""
        # 1. Сначала XOR между ключом и вектором
        key_iv_xor = self.binary_xor(key_binary, iv_binary)

        # 2. Разбиваем данные на блоки размером с ключ
        block_size = len(key_binary)
        blocks = [
            data_binary[i : i + block_size]
            for i in range(0, len(data_binary), block_size)
        ]

        encrypted_blocks = []
        prev_block = key_iv_xor

        for block in blocks:

            # XOR с предыдущим зашифрованным блоком (для первого - с key_iv_xor)
            encrypted_block = self.binary_xor(block, prev_block)

            encrypted_blocks.append(encrypted_block)
            prev_block = encrypted_block

        return "".join(encrypted_blocks)

    def binary_cbc_decrypt(self, encrypted_binary, key_binary, iv_binary):
        """Дешифрование в режиме CBC в обратном порядке"""
        # 1. Сначала XOR между ключом и вектором
        key_iv_xor = self.binary_xor(key_binary, iv_binary)

        # 2. Разбиваем зашифрованные данные на блоки
        block_size = len(key_binary)
        blocks = [
            encrypted_binary[i : i + block_size]
            for i in range(0, len(encrypted_binary), block_size)
        ]

        decrypted_blocks = []

        # Обрабатываем блоки с конца к началу
        for i in range(len(blocks) - 1, 0, -1):
            current_block = blocks[i]
            prev_block = blocks[i - 1]
            decrypted_block = self.binary_xor(current_block, prev_block)
            decrypted_blocks.append(decrypted_block)

        decrypted_blocks.append(self.binary_xor(blocks[0], key_iv_xor))
        # Разворачиваем результат, так как обрабатывали с конца
        decrypted_blocks.reverse()
        return "".join(decrypted_blocks)

    def binary_xor(self, bin1, bin2):
        """Выполняет XOR операцию между двумя бинарными строками"""
        result = []
        for i in range(len(bin1)):
            result.append("1" if bin1[i] != bin2[i] else "0")

        return "".join(result)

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

            # Обновляем бинарное представление
            if widget == self.entry_text:
                self.update_binary_text()
            elif widget == self.entry_key:
                self.update_binary_key()
            elif widget == self.entry_iv:
                self.update_binary_iv()

        except tk.TclError:
            # Если в буфере обмена нет текста
            pass

    def set_output_decrypted(self, text):
        self.output_decrypted.config(state="normal")
        self.output_decrypted.delete(1.0, tk.END)
        self.output_decrypted.insert(1.0, text)
        self.output_decrypted.config(state="disabled")


def main():
    root = tk.Tk()
    app = App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
