import random
import math


def extended_gcd(a, b):
    """Расширенный алгоритм Евклида для нахождения НОД и коэффициентов Безу"""
    if a == 0:
        return (b, 0, 1)
    else:
        g, y, x = extended_gcd(b % a, a)
        return (g, x - (b // a) * y, y)


def mod_inverse(a, m):
    """Нахождение обратного элемента по модулю с помощью расширенного алгоритма Евклида"""
    g, x, y = extended_gcd(a, m)
    if g != 1:
        return None  # Обратный элемент не существует
    else:
        return x % m


def fast_degree_mod(a, b, n):
    if n == 1:
        return 0

    binary_b = bin(b)[2:][::-1]
    result = a % n  # a0

    for i in range(1, len(binary_b)):
        if binary_b[i] == "0":
            result = (result**2) % n
        else:
            result = (result**2 * a) % n

    return result


def is_simple(n, k=None):
    """Тест Миллера-Рабина на простоту числа n"""

    if n <= 2:
        return "Неправильное n. По условию n > 2"
    if n % 2 == 0:
        return "составное"

    if k == None:
        k = int(math.log2(n))

    t = n - 1
    s = 0
    while t % 2 == 0:
        t //= 2
        s += 1

    for _ in range(k):
        a = random.randint(2, n - 2)
        x = fast_degree_mod(a, t, n)
        if x == 1 or x == n - 1:
            continue
        for __ in range(s - 1):
            x = fast_degree_mod(x, 2, n)
            if x == n - 1:
                break
            if x == 1:
                return False
        else:
            return "составное"
    return "вероятно простое"


def generate_simple(k):

    while True:
        n = random.getrandbits(k)
        n |= (1 << (k - 1)) | 1

        # Проверяем на простоту
        if is_simple(n) == "вероятно простое":
            return n


def generate_keys(k):
    """Генерация ключей RSA заданной битовой длины"""
    p = generate_simple(k // 2)
    q = generate_simple(k // 2)
    while q == p:
        q = generate_simple(k // 2)

    n = p * q
    qp = (p - 1) * (q - 1)

    e = 65537
    while extended_gcd(e, qp)[0] != 1:
        e = random.randint(2, qp - 1)

    # Вычисляем d как обратный элемент к e по модулю qp
    d = mod_inverse(e, qp)

    public_key = (n, e)
    private_key = (n, d)
    return public_key, private_key


def rsa_encrypt(message, public_key):
    """Шифрование сообщения с использованием открытого ключа"""
    n, e = public_key
    if message < 0 or message >= n:
        raise ValueError("Сообщение должно быть в диапазоне [0, n-1]")
    return pow(message, e, n)


def rsa_decrypt(ciphertext, private_key):
    """Расшифрование сообщения с использованием закрытого ключа"""
    n, d = private_key
    if ciphertext < 0 or ciphertext >= n:
        raise ValueError("Зашифрованное сообщение должно быть в диапазоне [0, n-1]")
    return pow(ciphertext, d, n)


def rsa_encrypt_string(message, public_key):
    """Посимвольное шифрование строки"""
    n, e = public_key
    max_char = n - 1
    encrypted_chars = []
    for char in message:
        char_code = ord(char)
        if char_code > max_char:
            raise ValueError(
                f"Код символа {char} ({char_code}) превышает максимально допустимое значение {max_char}"
            )
        encrypted_char = rsa_encrypt(char_code, public_key)
        encrypted_chars.append(str(encrypted_char))
    return " ".join(encrypted_chars)


def rsa_decrypt_string(ciphertext, private_key):
    """Посимвольное расшифрование строки"""
    n, d = private_key
    decrypted_chars = []
    for num_str in ciphertext.split():
        num = int(num_str)
        char_code = rsa_decrypt(num, private_key)
        decrypted_chars.append(chr(char_code))
    return "".join(decrypted_chars)


# Генерация ключей
public_key, private_key = generate_keys(60)

# Шифрование и расшифрование числа
number = 42
encrypted = rsa_encrypt(number, public_key)
decrypted = rsa_decrypt(encrypted, private_key)
print(f"Число: {number}, Зашифрованное: {encrypted}, Расшифрованное: {decrypted}")

# Шифрование и расшифрование строки
message = "Привет, RSA!"
encrypted_str = rsa_encrypt_string(message, public_key)
decrypted_str = rsa_decrypt_string(encrypted_str, private_key)
print(f"Сообщение: {message}")
print(f"Зашифрованное: {encrypted_str}")
print(f"Расшифрованное: {decrypted_str}")
