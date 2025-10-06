import re


def clean_text_file_english(input_file, output_file=None):
    """
    Удаляет из файла все символы, кроме английского алфавита и цифр

    Args:
        input_file (str): путь к исходному файлу
        output_file (str): путь к очищенному файлу (если None, заменяет исходный)
    """
    # Если выходной файл не указан, заменяем исходный
    if output_file is None:
        output_file = input_file

    try:
        # Читаем исходный файл
        with open(input_file, "r", encoding="utf-8") as file:
            content = file.read()

        # Удаляем ВСЕ символы, кроме английского алфавита и цифр
        cleaned_content = re.sub(r"[^a-zA-Z0-9]", "", content)

        # Записываем результат
        with open(output_file, "w", encoding="utf-8") as file:
            file.write(cleaned_content)

        print(f"File successfully processed: {output_file}")
        print(f"Removed all spaces, line breaks and other characters")

    except FileNotFoundError:
        print(f"Error: file '{input_file}' not found")
    except Exception as e:
        print(f"An error occurred: {e}")


# Пример использования
if __name__ == "__main__":
    # Замените 'input.txt' на путь к вашему файлу
    input_filename = "4 GRADE/Files/english_text.txt"
    output_filename = "4 GRADE/Files/english_text.txt"  # Можно указать None для замены исходного файла

    clean_text_file_english(input_filename, output_filename)
