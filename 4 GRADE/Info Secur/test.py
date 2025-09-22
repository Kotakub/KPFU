import tkinter as tk
from tkinter import ttk, messagebox
from collections import Counter


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Шифр Цезаря с частотным анализом")
        self.root.geometry("700x600")

        # UTF-8 диапазоны для разных языков
        self.utf8_ranges = {
            "ru": [
                (1040, 1071),  # Русские заглавные буквы (А-Я)
                (1072, 1103),  # Русские строчные буквы (а-я)
                (1025, 1025),  # Ё
                (1105, 1105),  # ё
            ],
            "en": [(65, 90), (97, 122)],  # A-Z  # a-z
        }

        # Частотные символы для разных языков
        self.frequent_chars = {
            "ru": "оеаинтсрвлкмдпуяыьгзбчйхжшюцщэфъ",
            "en": "etaoinshrdlcumwfgypbvkjxqz",
        }

        self.current_ranges = self.utf8_ranges["ru"]
        self.language_var = tk.StringVar(value="ru")

        self.setup_ui()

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

        # Поле для ввода текста
        ttk.Label(input_frame, text="Текст для шифрования:").grid(
            row=1, column=0, columnspan=2, sticky=tk.W, pady=(10, 5)
        )
        self.entry_text = ttk.Entry(input_frame, width=40)
        self.entry_text.grid(
            row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10)
        )

        # Добавляем валидацию для текстового поля
        vcmd_text = (self.root.register(self.validate_text), "%P")
        self.entry_text.configure(validate="key", validatecommand=vcmd_text)

        # Добавляем контекстное меню для вставки только в текстовое поле
        self.setup_context_menu(self.entry_text)

        # Поле для ввода ключа
        ttk.Label(input_frame, text="Ключ для шифра Цезаря:").grid(
            row=3, column=0, columnspan=2, sticky=tk.W, pady=(10, 5)
        )
        self.entry_shift = ttk.Entry(input_frame, width=20)
        self.entry_shift.grid(row=4, column=0, columnspan=2, sticky=tk.W, pady=(0, 10))

        # Валидация для числового поля
        vcmd_shift = (self.root.register(self.validate_shift), "%P")
        self.entry_shift.configure(validate="key", validatecommand=vcmd_shift)

        # Кнопка шифрования
        encrypt_button = ttk.Button(
            input_frame, text="Зашифровать", command=self.encrypt_data
        )
        encrypt_button.grid(row=6, column=0, columnspan=2, pady=(10, 20))

        # Фрейм для полей вывода
        output_frame = ttk.Frame(self.root, padding="10")
        output_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.S))

        # Поле вывода зашифрованного текста
        ttk.Label(output_frame, text="Зашифрованный текст:").grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5)
        )
        self.output_encrypted = tk.Text(
            output_frame, height=3, width=60, state="disabled"
        )
        self.output_encrypted.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Кнопка дешифровки
        decrypt_button = ttk.Button(
            output_frame,
            text="Дешифровать",
            command=self.decrypt_frequency,
        )
        decrypt_button.grid(row=2, column=0, pady=(10, 10))

        # Поле вывода дешифрованного текста
        ttk.Label(output_frame, text="Дешифрованный текст:").grid(
            row=3, column=0, sticky=tk.W, pady=(10, 5)
        )
        self.output_decrypted = tk.Text(
            output_frame, height=3, width=60, state="disabled"
        )
        self.output_decrypted.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Поле вывода предполагаемого ключа
        ttk.Label(output_frame, text="Предполагаемый ключ:").grid(
            row=5, column=0, sticky=tk.W, pady=(10, 5)
        )
        self.output_shift_guess = tk.Text(
            output_frame, height=1, width=60, state="disabled"
        )
        self.output_shift_guess.grid(row=6, column=0, sticky=(tk.W, tk.E), pady=(0, 10))

        # Кнопка очистки
        clear_button = ttk.Button(
            output_frame, text="Очистить все", command=self.clear_all
        )
        clear_button.grid(row=7, column=0, pady=(10, 0))

        # Настройка растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)
        input_frame.columnconfigure(1, weight=1)
        output_frame.columnconfigure(0, weight=1)

    def validate_shift(self, value):
        """Валидация поля сдвига"""
        if value == "" or value == "-":
            return True
        try:
            int(value)
            return True
        except ValueError:
            return False

    def validate_text(self, value):
        """Валидация текстового поля - разрешаем только символы из текущего языкового диапазона и цифры"""
        if value == "":
            return True

        # Проверяем каждый символ в новом значении
        for char in value:
            char_code = ord(char)
            # Разрешаем: символы из текущего диапазона, пробелы и цифры
            if (
                not self.is_text_char(char_code)
                and not char.isspace()
                and not char.isdigit()
            ):
                return False
        return True

    def change_language(self, event):
        """Изменение языка алфавита"""
        language = self.language_var.get()
        self.current_ranges = self.utf8_ranges[language]

        # Очищаем поле ввода текста при смене языка
        self.entry_text.delete(0, tk.END)

        messagebox.showinfo(
            "Язык изменен",
            f"Установлен {language.upper()} алфавит. "
            f"Теперь можно вводить только символы этого алфавита.",
        )

    def is_text_char(self, char_code):
        """Проверяет, является ли символ текстовым для текущего языка"""
        for range_min, range_max in self.current_ranges:
            if range_min <= char_code <= range_max:
                return True
        return False

    def caesar_cipher(self, text, shift, mode="encrypt"):
        """Шифр Цезаря с поддержкой UTF-8 символов"""
        result = ""

        for char in text:
            char_code = ord(char)

            if self.is_text_char(char_code):
                # Шифруем только текстовые символы
                if mode == "encrypt":
                    new_code = char_code + shift
                else:
                    new_code = char_code - shift

                # Находим диапазон для текущего символа
                for range_min, range_max in self.current_ranges:
                    if range_min <= char_code <= range_max:
                        range_size = range_max - range_min + 1
                        # Нормализуем сдвиг в пределах диапазона
                        if mode == "encrypt":
                            new_code = range_min + (new_code - range_min) % range_size
                        else:
                            new_code = range_max - (range_max - new_code) % range_size
                        break

                result += chr(new_code)
            else:
                # Не текстовые символы остаются без изменений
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
            encrypted_text = self.caesar_cipher(input_text, shift, "encrypt")
            self.set_output_encrypted(encrypted_text)
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный сдвиг!")

    def decrypt_frequency(self):
        """Дешифровка методом частотного анализа"""
        encrypted_text = self.get_output_encrypted()

        if not encrypted_text:
            messagebox.showerror("Ошибка", "Нет зашифрованного текста для дешифровки!")
            return

        # Находим наиболее вероятный сдвиг
        best_shift = self.find_best_shift(encrypted_text)

        # Дешифруем с найденным сдвигом
        decrypted_text = self.caesar_cipher(encrypted_text, best_shift, "decrypt")

        self.set_output_decrypted(decrypted_text)
        self.set_output_shift_guess(str(best_shift))

    def find_best_shift(self, text):
        """Находит наиболее вероятный сдвиг методом частотного анализа"""
        # Фильтруем только текстовые символы
        text_chars = [char for char in text if self.is_text_char(ord(char))]

        if not text_chars:
            return 0

        # Считаем частоту символов
        char_counts = Counter(text_chars)
        if not char_counts:
            return 0

        most_common_char = char_counts.most_common(1)[0][0]
        most_common_code = ord(most_common_char)

        # Определяем ожидаемый самый частый символ для текущего языка
        language = self.language_var.get()
        expected_char = self.frequent_chars[language][0]
        expected_code = ord(expected_char)

        # Вычисляем сдвиг
        shift = most_common_code - expected_code

        # Нормализуем сдвиг в пределах диапазона
        range_min, range_max = self.current_ranges[0]  # Берем первый диапазон
        range_size = range_max - range_min + 1

        if shift < 0:
            shift += range_size

        return shift % range_size

    def clear_all(self):
        """Очистка всех полей"""
        self.entry_text.delete(0, tk.END)
        self.entry_shift.delete(0, tk.END)
        self.set_output_encrypted("")
        self.set_output_decrypted("")
        self.set_output_shift_guess("")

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

            # Фильтруем текст - оставляем только разрешенные символы
            filtered_text = ""
            for char in clipboard_text:
                char_code = ord(char)
                if self.is_text_char(char_code) or char.isspace() or char.isdigit():
                    filtered_text += char

            # Вставляем отфильтрованный текст
            widget.insert(tk.INSERT, filtered_text)
        except tk.TclError:
            # Если в буфере обмена нет текста
            pass

    # Методы для работы с полями вывода (ДОЛЖНЫ БЫТЬ НА УРОВНЕ КЛАССА!)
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
