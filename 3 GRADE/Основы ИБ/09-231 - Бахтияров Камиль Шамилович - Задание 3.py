import random
import math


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


while True:
    print(
        """
===============================================
09-231 - Бахтияров Камиль Шамилович - Задание 3
1. Проверить число на простоту
2. Сгенерировать простое число
3. Выход
"""
    )

    choice = input("\nВыберите действие (1-3): ").strip()

    if choice == "1":
        num = int(input("Введите число для проверки (n > 2): "))
        rounds = input(f"Введите количество раундов (k): ")

        if rounds.strip() == "":
            isSimple = is_simple(num)
        else:
            isSimple = is_simple(num, int(rounds))

        print(f"{num} - {isSimple}")

    elif choice == "2":
        bits = int(
            input("Введите количество бит для генерации простого числа (k > 2): ")
        )
        if bits < 3:
            print("Количество бит должно быть > 2")
        else:
            simple = generate_simple(bits)
            print(f"Сгенерированное простое число: {simple}")
            print(f"Двоичное представление: {bin(simple)[2:]}")
            print(f"Количество бит: {simple.bit_length()}")

    elif choice == "3":
        print("Выход из программы")
        break

    else:
        print("Неверный выбор. Попробуйте снова.")
