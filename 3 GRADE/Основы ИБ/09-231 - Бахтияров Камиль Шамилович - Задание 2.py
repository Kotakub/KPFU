import random
import secrets
import math
import timeit


k = 100
print(f"Заданная битовая длина числа: {k}")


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


def getNumRandint(k, odd=False):
    if k <= 0:
        raise ValueError("k должно быть > 0")
    a = 2 ** (k - 1)
    b = (2**k) - 1
    num = random.randint(a, b)

    if num % 2 == 0 and odd:
        if num + 1 > b:
            num -= 1
        else:
            num += 1
    return num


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


def getNumRandbelow(k, odd=False):
    if k <= 1:
        raise ValueError("k должно быть > 1")

    b = 2**k
    num = secrets.randbelow(b)

    if num < (2 ** (k - 1)):
        num += 2 ** (k - 1)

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


# Функции с побитовыми операциями


def getNumRandint_new(k, odd=False):
    if k <= 0:
        raise ValueError("k должно быть > 0")
    a = 2 ** (k - 1)
    b = (2**k) - 1
    num = random.randint(a, b)

    if odd:
        num |= 1

    return num


def getNumGetRandBits_new(k, odd=False):
    if k <= 0:
        raise ValueError("k должно быть > 0")

    num = random.getrandbits(k)

    num |= 1 << (k - 1)

    if odd:
        num |= 1
    return num


def getNumRandbits_new(k, odd=False):
    if k <= 1:
        raise ValueError("k должно быть > 1")

    num = secrets.randbits(k)

    num |= 1 << (k - 1)

    if odd:
        num |= 1
    return num


def getNumRandbelow_new(k, odd=False):
    if k <= 1:
        raise ValueError("k должно быть > 1")

    b = 2**k
    num = secrets.randbelow(b)

    num |= 1 << (k - 1)

    if odd:
        num |= 1
    return num


def getNumTokenbytes_new(k, odd=False):
    if k <= 1:
        raise ValueError("k должно быть > 1")

    len = math.ceil(k / 8)

    num = int.from_bytes(secrets.token_bytes(len), byteorder="big")
    num %= 2**k

    num |= 1 << (k - 1)

    if odd:
        num |= 1
    return num


# Сравнение функций
m = 10000
print(f"Сравнения времени выполнения для {m} итераций:\n")


# randint
time1 = timeit.timeit(lambda: getNumRandint(k), number=m)
time2 = timeit.timeit(lambda: getNumRandint_new(k), number=m)
print(f"randint:")
print(f"{time1} Оригинальная версия")
print(f"{time2} Побитовая версия")
print("=")

# getrandbits
time1 = timeit.timeit(lambda: getNumGetRandBits(k), number=m)
time2 = timeit.timeit(lambda: getNumGetRandBits_new(k), number=m)
print(f"getrandbits:")
print(f"{time1} Оригинальная версия")
print(f"{time2} Побитовая версия")
print("=")

# secrets.randbits
time1 = timeit.timeit(lambda: getNumRandbits(k), number=m)
time2 = timeit.timeit(lambda: getNumRandbits_new(k), number=m)
print(f"secrets.randbits:")
print(f"{time1} Оригинальная версия")
print(f"{time2} Побитовая версия")
print("=")

# secrets.randbelow
time1 = timeit.timeit(lambda: getNumRandbelow(k), number=m)
time2 = timeit.timeit(lambda: getNumRandbelow_new(k), number=m)
print(f"secrets.randbelow:")
print(f"{time1} Оригинальная версия")
print(f"{time2} Побитовая версия")
print("=")

# secrets.token_bytes
time1 = timeit.timeit(lambda: getNumTokenbytes(k), number=m)
time2 = timeit.timeit(lambda: getNumTokenbytes_new(k), number=m)
print(f"secrets.token_bytes:")
print(f"{time1} Оригинальная версия")
print(f"{time2} Побитовая версия")
print("=")
