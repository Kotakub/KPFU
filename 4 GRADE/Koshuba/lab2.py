import math
import random
import numpy as np


def lab_work_random_points(R=20, n=10, seed=None):
    """
    Лабораторная работа со случайными точками на окружности

    Parameters:
    R - радиус окружности
    n - количество точек
    seed - seed для случайного генератора (для воспроизводимости)
    """

    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)

    print(f"Параметры: R = {R}, n = {n}")
    print("=" * 50)

    # 1. Вычисляем веса r_i
    r = []
    print("Веса r_i:")
    for i in range(1, n + 1):
        r_i = 5 + 4 * math.sin(i * 3)
        r.append(r_i)
        print(f"r_{i} = {round(r_i, 2)}")

    # 2. Генерируем случайные точки на окружности
    points = []
    print(f"\nСлучайные точки на окружности (R = {R}):")

    for k in range(n):
        # Случайный угол от 0 до 2π
        angle = random.uniform(0, 2 * math.pi)
        a1 = R * math.cos(angle)
        a2 = R * math.sin(angle)
        points.append((a1, a2))
        print(
            f"Точка {k+1}: угол = {round(angle, 2)} рад, координаты = ({round(a1, 2)}, {round(a2, 2)})"
        )

    # Проверка, что все точки лежат на окружности
    print(f"\nПроверка расстояний до центра:")
    for k, (a1, a2) in enumerate(points, 1):
        distance = math.sqrt(a1**2 + a2**2)
        print(f"Точка {k}: расстояние = {round(distance, 2)} (ожидалось {R})")

    # 3. Вычисляем знаменатель S
    S = sum(r)
    print(f"\nЗнаменатель S = sum(r_i) = {round(S, 2)}")

    # 4. Вычисляем числители
    numerator_x1 = 0
    numerator_x2 = 0

    print("\nВычисление числителей:")
    for k in range(n):
        a1k, a2k = points[k]
        term_x1 = r[k] * a1k
        term_x2 = r[k] * a2k
        numerator_x1 += term_x1
        numerator_x2 += term_x2
        print(
            f"Точка {k+1}: {round(r[k], 2)} × {round(a1k, 2)} = {round(term_x1, 2)}, "
            f"{round(r[k], 2)} × {round(a2k, 2)} = {round(term_x2, 2)}"
        )

    # 5. Вычисляем итоговые координаты
    x1_star = numerator_x1 / S
    x2_star = numerator_x2 / S

    print(f"\nРезультат:")
    print(f"x1* = {round(numerator_x1, 2)} / {round(S, 2)} = {round(x1_star, 2)}")
    print(f"x2* = {round(numerator_x2, 2)} / {round(S, 2)} = {round(x2_star, 2)}")
    print(f"\nИтоговые координаты: ({round(x1_star, 2)}, {round(x2_star, 2)})")

    return x1_star, x2_star, points, r


# Запускаем с разными seed'ами для демонстрации
print("=== ПЕРВЫЙ ЗАПУСК (seed=42) ===")
x1_1, x2_1, points1, r1 = lab_work_random_points(seed=42)

print("\n\n=== ВТОРОЙ ЗАПУСК (seed=123) ===")
x1_2, x2_2, points2, r2 = lab_work_random_points(seed=123)

print("\n\n=== ТРЕТИЙ ЗАПУСК (без seed - полностью случайно) ===")
x1_3, x2_3, points3, r3 = lab_work_random_points()
