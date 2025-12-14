import math
import numpy as np
from collections import defaultdict
from functools import lru_cache


def legendre_symbol(a, p):
    """Вычисление символа Лежандра (a|p)."""
    return pow(a, (p - 1) // 2, p)


def is_quadratic_residue(a, p):
    """Проверка, является ли a квадратичным вычетом по модулю p."""
    return legendre_symbol(a, p) == 1


def build_factor_base(n, B):
    """Построение факторной базы: простые числа <= B, для которых n — квадратичный вычет."""
    factor_base = [-1]
    for p in range(2, B + 1):
        if all(p % i != 0 for i in range(2, int(math.sqrt(p)) + 1)):
            if is_quadratic_residue(n % p, p):
                factor_base.append(p)
    return factor_base


def sieve_smooth_numbers(n, M, factor_base):
    """Просеивание чисел x^2 - n для x в диапазоне [sqrt(n)+1, sqrt(n)+M]."""
    sqrt_n = int(math.isqrt(n))
    sieve_array = [x * x - n for x in range(sqrt_n + 1, sqrt_n + M + 1)]
    factorizations = [{} for _ in range(M)]

    for p in factor_base:
        if p == -1:
            continue
        # Находим решения x^2 ≡ n (mod p)
        roots = []
        for x in range(p):
            if (x * x - n) % p == 0:
                roots.append(x)

        for root in roots:
            start = (sqrt_n + 1 - root) % p
            if start < 0:
                start += p
            for idx in range(start, M, p):
                while sieve_array[idx] % p == 0:
                    sieve_array[idx] //= p
                    factorizations[idx][p] = factorizations[idx].get(p, 0) + 1

    # Обработка -1 (знака)
    for idx in range(M):
        if sieve_array[idx] < 0:
            factorizations[idx][-1] = 1
            sieve_array[idx] = -sieve_array[idx]

    # Сбор B-гладких чисел
    smooth_numbers = []
    smooth_indices = []
    smooth_factorizations = []

    for idx in range(M):
        if sieve_array[idx] == 1:
            smooth_numbers.append((sqrt_n + 1 + idx) ** 2 - n)
            smooth_indices.append(sqrt_n + 1 + idx)
            smooth_factorizations.append(factorizations[idx])

    return smooth_numbers, smooth_indices, smooth_factorizations


def build_exponent_matrix(smooth_factorizations, factor_base):
    """Построение матрицы показателей степеней по модулю 2."""
    matrix = []
    for fact in smooth_factorizations:
        row = []
        for p in factor_base:
            exp = fact.get(p, 0) % 2
            row.append(exp)
        matrix.append(row)
    return np.array(matrix, dtype=int)


def gaussian_elimination_mod2(matrix):
    """Гауссово исключение по модулю 2."""
    m, n = matrix.shape
    used = [False] * m
    for col in range(n):
        # Поиск строки с единицей в текущем столбце
        row = None
        for r in range(m):
            if matrix[r, col] == 1 and not used[r]:
                row = r
                break
        if row is None:
            continue
        used[row] = True
        # Обнуляем столбец в других строках
        for r in range(m):
            if r != row and matrix[r, col] == 1:
                matrix[r] = (matrix[r] + matrix[row]) % 2
    return matrix, used


def find_null_vector(matrix, used):
    """Нахождение нетривиального решения системы Ax = 0 mod 2."""
    m, n = matrix.shape
    free_vars = list(range(n))
    basis_vars = []

    # Определяем базисные переменные
    for r in range(m):
        if used[r]:
            for c in range(n):
                if matrix[r, c] == 1:
                    basis_vars.append(c)
                    if c in free_vars:
                        free_vars.remove(c)
                    break

    # Пробуем установить свободную переменную в 1
    for f in free_vars:
        solution = [0] * n
        solution[f] = 1
        for r in range(m):
            if used[r]:
                for c in range(n):
                    if matrix[r, c] == 1:
                        # Выражаем базисную переменную через свободные
                        sum_mod2 = (
                            sum(
                                solution[j]
                                for j in range(n)
                                if matrix[r, j] == 1 and j != c
                            )
                            % 2
                        )
                        solution[c] = sum_mod2
                        break
        # Проверяем, что решение нетривиальное
        if any(solution):
            return solution
    return None


def quadratic_sieve(n, B, M):
    """Основной алгоритм квадратичного решета."""
    # 1. Построение факторной базы
    factor_base = build_factor_base(n, B)
    print(f"Факторная база: {factor_base}")

    # 2. Просеивание
    smooth_nums, smooth_x, smooth_facts = sieve_smooth_numbers(n, M, factor_base)
    print(f"Найдено {len(smooth_nums)} гладких чисел")

    if len(smooth_nums) < len(factor_base):
        raise ValueError(f"Недостаточно гладких чисел. Увеличьте B или M.")

    # 3. Построение матрицы и решение системы
    matrix = build_exponent_matrix(smooth_facts, factor_base)
    matrix_T = matrix.T
    reduced_matrix, used = gaussian_elimination_mod2(matrix_T.copy())

    solution = find_null_vector(reduced_matrix, used)
    if solution is None:
        raise ValueError("Не удалось найти нетривиальное решение")

    # 4. Нахождение делителя
    X = 1
    Y = 1
    for idx, coeff in enumerate(solution):
        if coeff == 1:
            X *= smooth_x[idx]
            Y *= smooth_nums[idx]

    Y = int(math.isqrt(Y))
    gcd1 = math.gcd(X - Y, n)
    gcd2 = math.gcd(X + Y, n)

    return gcd1, gcd2, X, Y


# Пример использования
if __name__ == "__main__":
    # Пример числа из статьи: n = 112093
    n = 344572667627327574872986520507
    B = 10000  # Граница гладкости
    M = 16616656495630665658  # Диапазон просеивания

    try:
        d1, d2, X, Y = quadratic_sieve(n, B, M)
        print(f"X = {X}, Y = {Y}")
        print(f"НОД(X - Y, n) = {d1}")
        print(f"НОД(X + Y, n) = {d2}")
        if d1 not in (1, n):
            print(f"Найден делитель: {d1}")
            print(f"Второй делитель: {n // d1}")
        elif d2 not in (1, n):
            print(f"Найден делитель: {d2}")
            print(f"Второй делитель: {n // d2}")
        else:
            print("Тривиальные делители, попробуйте другие параметры B и M.")
    except ValueError as e:
        print(f"Ошибка: {e}")
