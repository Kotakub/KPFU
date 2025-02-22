class LZW:
    def encode(self, input_string):
        # Инициализация словаря для всех символов в строке
        dictionary = {chr(i): i for i in range(256)}
        current_string = ""
        codes = []
        code_index = 256

        for symbol in input_string:
            current_string_plus_symbol = current_string + symbol
            if current_string_plus_symbol in dictionary:
                current_string = current_string_plus_symbol
            else:
                if current_string:  # Проверяем, что current_string не пустой
                    codes.append(dictionary[current_string])
                # Добавляем новую последовательность в словарь
                dictionary[current_string_plus_symbol] = code_index
                code_index += 1
                current_string = symbol

        if current_string:  # Добавляем последний код, если current_string не пустой
            codes.append(dictionary[current_string])

        return codes

    def decode(self, codes):
        # Инициализация словаря для всех символов в строке
        dictionary = {i: chr(i) for i in range(256)}
        current_code = codes[0]
        current_string = dictionary[current_code]
        decoded_string = current_string
        code_index = 256

        for code in codes[1:]:
            if code in dictionary:
                entry = dictionary[code]
            elif code == code_index:
                entry = current_string + current_string[0]
            else:
                raise ValueError("Invalid LZW code")

            decoded_string += entry

            # Добавление новой последовательности в словарь
            dictionary[code_index] = current_string + entry[0]
            code_index += 1
            current_string = entry

        return decoded_string


# Пример использования
lzw = LZW()
input_data = "привет_сука"
encoded = lzw.encode(input_data)
decoded = lzw.decode(encoded)

print("Encoded:", encoded)
print("Decoded:", decoded)
