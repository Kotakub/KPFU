import math
import time


def GrCoDe(A, B):
    # Исключение
    if A * B == 0:
        return A + B, 0

    A = max(A, B)  # A > gcd
    gcd = min(A, B)  # gcd < A

    k = 0
    # Алгоритм Евклида для НОД
    while True:
        k += 1
        if A % gcd > 0:
            A, gcd = gcd, (A % gcd)
        else:
            return gcd, k


examples = [(int("9" * 4300), int("8" * 4300)), (210, 45), (77, 7), (100, 0), (100, 1)]
s_t = time.time()
for example in examples:
    a, b = example
    print(f"example: ({a},{b})")

    start_time = time.time()
    math_gcd = math.gcd(a, b)
    t = time.time() - start_time
    print(f"math: ({math_gcd}); Time: {t}")

    start_time = time.time()
    gcd, count = GrCoDe(a, b)
    t = time.time() - start_time
    print(f"my: ({gcd},{count}); Time: {t}\n=")

print(f"all time: {time.time() - s_t}")
