import random
import secrets
import math
import timeit

k = 100  # Заданная битовая длина


# 1. Реализация с использованием побитовых операций
def generate_with_bitwise(k, odd=False):
    if k <= 0:
        raise ValueError("k должно быть > 0")

    # Генерируем случайное число с k битами
    num = random.getrandbits(k)

    # Устанавливаем старший бит, чтобы гарантировать длину k бит
    num |= 1 << (k - 1)

    # Если нужно нечётное число
    if odd:
        num |= 1  # Устанавливаем младший бит

    return num


# 2. Криптографически безопасная версия с побитовыми операциями
def generate_secure_with_bitwise(k, odd=False):
    if k <= 0:
        raise ValueError("k должно быть > 0")

    # Генерируем криптографически безопасное случайное число
    num = secrets.randbits(k)

    # Устанавливаем старший бит
    num |= 1 << (k - 1)

    # Если нужно нечётное число
    if odd:
        num |= 1

    return num


# 3. Ваши оригинальные функции (для сравнения)
def getNumGetRandBits(k, odd=False):
    if k <= 0:
        raise ValueError("k должно быть > 0")
    num = random.getrandbits(k)
    if num < (2 ** (k - 1)):
        num += 2 ** (k - 1)

    b = (2**k) - 1
    if num % 2 == 0 and odd:
        if num + 1 > b:
            num -= 1
        else:
            num += 1
    return num


def getNumRandbits(k, odd=False):
    if k <= 1:
        raise ValueError("k должно быть > 1")
    num = secrets.randbits(k)
    if num < (2 ** (k - 1)):
        num += 2 ** (k - 1)

    b = (2**k) - 1
    if num % 2 == 0 and odd:
        if num + 1 > b:
            num -= 1
        else:
            num += 1
    return num


# Тестирование функций
print(f"Заданная длина: {k} бит")

# Генерация чисел с побитовыми операциями
num_bitwise = generate_with_bitwise(k)
print(f"\nЧисло с побитовыми операциями: {num_bitwise}")
print(f"Битовая длина: {num_bitwise.bit_length()} (должно быть {k})")

num_bitwise_odd = generate_with_bitwise(k, odd=True)
print(f"\nНечётное число с побитовыми операциями: {num_bitwise_odd}")
print(f"Битовая длина: {num_bitwise_odd.bit_length()} (должно быть {k})")

# Криптографически безопасная генерация
num_secure = generate_secure_with_bitwise(k)
print(f"\nКриптографически безопасное число: {num_secure}")
print(f"Битовая длина: {num_secure.bit_length()} (должно быть {k})")

# Сравнение производительности
print("\nСравнение производительности:")
iterations = 1000

# Время выполнения побитовой версии
bitwise_time = timeit.timeit(lambda: generate_with_bitwise(k), number=iterations)
print(f"Побитовая версия: {bitwise_time:.5f} сек для {iterations} итераций")

# Время выполнения оригинальной версии
original_time = timeit.timeit(lambda: getNumGetRandBits(k), number=iterations)
print(f"Оригинальная версия: {original_time:.5f} сек для {iterations} итераций")

# Время выполнения криптографически безопасной побитовой версии
secure_bitwise_time = timeit.timeit(
    lambda: generate_secure_with_bitwise(k), number=iterations
)
print(
    f"Криптографически безопасная побитовая версия: {secure_bitwise_time:.5f} сек для {iterations} итераций"
)

# Время выполнения оригинальной криптографически безопасной версии
secure_original_time = timeit.timeit(lambda: getNumRandbits(k), number=iterations)
print(
    f"Оригинальная криптографически безопасная версия: {secure_original_time:.5f} сек для {iterations} итераций"
)


# Вычисление НОД (как в вашем оригинальном коде)
def GrCoDe(A, B):
    if A * B == 0:
        return A + B, 0

    gcd = min(A, B)
    A = max(A, B)

    k = 0
    while True:
        k += 1
        if A % gcd > 0:
            A, gcd = gcd, (A % gcd)
        else:
            return gcd, k


num1 = generate_with_bitwise(k)
num2 = generate_secure_with_bitwise(k)
gcd, steps = GrCoDe(num1, num2)
print(
    f"\nПервое число: {num1}\nВторое число: {num2}\nНОД: {gcd}\nКоличество шагов: {steps}"
)
