import random
import secrets
import math

k = 40
print(f"Заданная длина: {k}")
print("1.")
print(" a)")
print("  i)")


def GrCoDe(A, B):
    # Исключение
    if A * B == 0:
        return A + B, 0

    gcd = min(A, B)  # gcd < A
    A = max(A, B)  # A > gcd

    k = 0
    # Алгоритм Евклида для НОД
    while True:
        k += 1
        if A % gcd > 0:
            A, gcd = gcd, (A % gcd)
        else:
            return gcd, k


def getNumRandint(k):
    if k <= 0:
        raise ValueError("k должно быть > 0")
    a = 2 ** (k - 1)
    b = (2**k) - 1
    num = random.randint(a, b)
    return num


def getNumGetRandBits(k):
    if k <= 0:
        raise ValueError("k должно быть > 0")
    num = random.getrandbits(k)
    if num < (2 ** (k - 1)):
        num += 2 ** (k - 1)
    return num


def getNumRandintOdd(k):
    num = getNumRandint(k)
    b = (2**k) - 1
    if num % 2 == 0:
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


def getNumRandbelow(k, odd=False):
    if k <= 1:
        raise ValueError("k должно быть > 1")
    num = secrets.randbelow(k)
    if num < (2 ** (k - 1)):
        num += 2 ** (k - 1)

    b = (2**k) - 1
    if num % 2 == 0 and odd:
        if num + 1 > b:
            num -= 1
        else:
            num += 1
    return num


def getNumTokenbytes(k, odd=False):
    if k <= 1:
        raise ValueError("k должно быть > 1")

    l = math.ceil(k / 8)
    num = int.from_bytes(secrets.token_bytes(l), byteorder="big")
    num %= 2**k

    if num < (2 ** (k - 1)):
        num += 2 ** (k - 1)

    b = (2**k) - 1
    if num % 2 == 0 and odd:
        if num + 1 > b:
            num -= 1
        else:
            num += 1
    return num


num = getNumRandint(k)
print(
    f"   Число(randint): {num}. Проверка битовой длины: {num.bit_length()} (должно быть {k})"
)


print("  ii)")
num = getNumGetRandBits(k)
print(
    f"   Число(getrandbits): {num}. Проверка битовой длины: {num.bit_length()} (должно быть {k})"
)

print(" б)")
num = getNumRandintOdd(k)
print(
    f"  Число(randint)(нечётное): {num}. Проверка битовой длины: {num.bit_length()} (должно быть {k})"
)

print("2.")
print(" a)")
num = getNumRandbits(k)
print(
    f"  Число(secrets.randbits): {num}. Проверка битовой длины: {num.bit_length()} (должно быть {k})"
)
num = getNumRandbits(k, True)
print(
    f"  Число(secrets.randbits)(нечётное): {num}. Проверка битовой длины: {num.bit_length()} (должно быть {k})"
)
print(" б)")
num = getNumRandbelow(k)
print(
    f"  Число(secrets.randbelow): {num}. Проверка битовой длины: {num.bit_length()} (должно быть {k})"
)
num = getNumRandbelow(k, True)
print(
    f"  Число(secrets.randbelow)(нечётное): {num}. Проверка битовой длины: {num.bit_length()} (должно быть {k})"
)
print(" в)")
num = getNumTokenbytes(k)
print(
    f"  Число(secrets.token_bytes): {num}. Проверка битовой длины: {num.bit_length()} (должно быть {k})"
)
num = getNumTokenbytes(k, True)
print(
    f"  Число(secrets.token_bytes)(нечётное): {num}. Проверка битовой длины: {num.bit_length()} (должно быть {k})"
)

print("3.")
num1 = getNumRandbelow(k)
num2 = getNumTokenbytes(k)
gcd, steps = GrCoDe(num1, num2)
print(
    f" Первое число: {num1}\n Второе число: {num2}\n НОД: {gcd}\n Количество шагов: {steps}"
)
