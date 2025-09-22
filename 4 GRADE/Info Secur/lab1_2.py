import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from collections import Counter


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Шифр Цезаря с частотным анализом")
        self.root.geometry("700x700")

        # UTF-8 диапазоны для разных языков
        self.utf8_ranges = {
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

        self.current_ranges = self.utf8_ranges["ru"]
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

        ttk.Label(input_frame, text="Ключ для шифра Цезаря:").grid(
            row=5, column=0, columnspan=2, sticky=tk.W, pady=(10, 5)
        )
        self.entry_shift = ttk.Entry(input_frame, width=20)
        self.entry_shift.grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))

        vcmd_shift = (self.root.register(self.validate_shift), "%P")
        self.entry_shift.configure(validate="key", validatecommand=vcmd_shift)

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

        # Кнопка взлома частотным анализом
        crack_button = ttk.Button(
            decrypt_frame,
            text="Взломать (частотный анализ)",
            command=self.crack_frequency,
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
        self.output_shift_guess = tk.Text(
            output_frame, height=1, width=60, state="disabled"
        )
        self.output_shift_guess.grid(row=6, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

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

    def validate_shift(self, value):
        """Валидация поля сдвига с ограничением диапазона"""
        if value == "" or value == "-":
            return True
        try:
            shift = int(value)
            # Ограничиваем ключ диапазоном [-alphabet_size, alphabet_size]
            if -self.alphabet_size <= shift <= self.alphabet_size:
                return True
            return False
        except ValueError:
            return False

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
        self.current_ranges = self.utf8_ranges[language]
        self.update_alphabet()

        self.entry_text.delete(0, tk.END)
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

    def caesar_cipher(self, text, shift, mode="encrypt"):
        """Шифр Цезаря с использованием массива символов"""
        result = ""

        for char in text:
            if char in self.alphabet_chars:
                original_index = self.alphabet_chars.index(char)

                if mode == "encrypt":
                    new_index = (original_index + shift) % self.alphabet_size
                else:
                    new_index = (original_index - shift) % self.alphabet_size

                result += self.alphabet_chars[new_index]
            else:
                result += char

        return result

    def encrypt_data(self):
        """Шифрование текста"""
        input_text = self.entry_text.get()
        shift_text = self.entry_shift.get()

        if not input_text:
            messagebox.showerror("Ошибка", "Введите текст для шифрования!")
            return

        if not shift_text:
            messagebox.showerror("Ошибка", "Введите сдвиг!")
            return

        try:
            shift = int(shift_text)
            # Нормализуем ключ в пределах алфавита
            shift = shift % self.alphabet_size
            encrypted_text = self.caesar_cipher(input_text, shift, "encrypt")
            self.set_output_encrypted(encrypted_text)
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный сдвиг!")

    def decrypt_with_key(self):
        """Дешифрование с использованием введенного ключа"""
        encrypted_text = self.get_output_encrypted()
        shift_text = self.entry_shift.get()

        if not encrypted_text:
            messagebox.showerror("Ошибка", "Нет зашифрованного текста для дешифровки!")
            return

        if not shift_text:
            messagebox.showerror("Ошибка", "Введите ключ для дешифрования!")
            return

        try:
            shift = int(shift_text)
            # Нормализуем ключ в пределах алфавита
            shift = shift % self.alphabet_size
            decrypted_text = self.caesar_cipher(encrypted_text, shift, "decrypt")

            self.set_output_decrypted(decrypted_text)
            self.set_output_shift_guess(f"Использован ключ: {shift}")

        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный ключ!")

    def crack_frequency(self):
        """Взлом шифра методом частотного анализа"""
        encrypted_text = self.get_output_encrypted()

        if not encrypted_text:
            messagebox.showerror("Ошибка", "Нет зашифрованного текста для взлома!")
            return

        # Находим наиболее вероятный сдвиг
        best_shift = self.find_best_shift(encrypted_text)

        # Дешифруем с найденным сдвигом
        decrypted_text = self.caesar_cipher(encrypted_text, best_shift, "decrypt")

        self.set_output_decrypted(decrypted_text)
        self.set_output_shift_guess(f"Предполагаемый ключ: {best_shift}")

    def find_best_shift(self, text):
        """Находит наиболее вероятный сдвиг методом частотного анализа"""
        # Фильтруем только символы алфавита (без пробелов и других символов)
        text_chars = [char for char in text if char in self.alphabet_chars]

        if not text_chars:
            return 0

        # Считаем частоту символов
        char_counts = Counter(text_chars)
        if not char_counts:
            return 0

        most_common_char = char_counts.most_common(1)[0][0]
        most_common_index = self.alphabet_chars.index(most_common_char)

        # Определяем ожидаемый самый частый символ для текущего языка
        language = self.language_var.get()
        expected_char = self.frequent_chars[language][0]
        expected_index = self.alphabet_chars.index(expected_char)

        # Вычисляем сдвиг
        shift = most_common_index - expected_index

        # Нормализуем сдвиг
        if shift < 0:
            shift += self.alphabet_size

        return shift % self.alphabet_size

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

    def set_output_shift_guess(self, text):
        self.output_shift_guess.config(state="normal")
        self.output_shift_guess.delete(1.0, tk.END)
        self.output_shift_guess.insert(1.0, text)
        self.output_shift_guess.config(state="disabled")


def main():
    root = tk.Tk()
    app = App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
