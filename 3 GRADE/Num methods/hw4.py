import numpy as np
import matplotlib.pyplot as plt
from math import sin, cos, atan2, radians, degrees


def runge_kutta_2nd_order(f, y0, t_span, h):
    """
    Реализация метода Рунге-Кутты 2-го порядка (метод средней точки)

    Параметры:
    f - функция правых частей системы ОДУ (dy/dt = f(t, y))
    y0 - начальные условия
    t_span - интервал интегрирования [t0, t_end]
    h - шаг интегрирования

    Возвращает:
    t - массив временных точек
    y - массив решений в соответствующих временных точках
    """
    t0, t_end = t_span
    t = np.arange(t0, t_end + h, h)
    n = len(t)
    y = np.zeros((n, len(y0)))
    y[0] = y0

    for i in range(n - 1):
        k1 = f(t[i], y[i])
        k2 = f(t[i] + h / 2, y[i] + h / 2 * k1)
        y[i + 1] = y[i] + h * k2

    return t, y


def projectile_motion(t, y, m, C, rho, S, g):
    """
    Функция правых частей для системы уравнений движения снаряда

    Параметры:
    t - время (не используется, но нужен для совместимости с решателем)
    y - вектор состояния [x, y, vx, vy]
    m - масса снаряда
    C - коэффициент лобового сопротивления
    rho - плотность воздуха
    S - площадь поперечного сечения
    g - ускорение свободного падения

    Возвращает:
    dy/dt - производные [vx, vy, ax, ay]
    """
    x, y_pos, vx, vy = y
    v = np.sqrt(vx**2 + vy**2)
    theta = atan2(vy, vx)

    # Коэффициент сопротивления
    k = 0.5 * C * rho * S

    # Ускорения
    ax = -k * v**2 * cos(theta) / m
    ay = -k * v**2 * sin(theta) / m - g

    return np.array([vx, vy, ax, ay])


def solve_projectile(
    v0, theta0, m=15, C=0.2, rho=1.29, S=0.25, g=9.81, h=0.01, t_end=20
):
    """
    Решение задачи о полете снаряда

    Параметры:
    v0 - начальная скорость (м/с)
    theta0 - начальный угол (градусы)
    m - масса снаряда (кг)
    C - коэффициент лобового сопротивления
    rho - плотность воздуха (кг/м^3)
    S - площадь поперечного сечения (м^2)
    g - ускорение свободного падения (м/с^2)
    h - шаг интегрирования (с)
    t_end - конечное время моделирования (с)

    Возвращает:
    t - массив времен
    sol - массив решений [x, y, vx, vy] для каждого времени
    """
    # Преобразуем угол в радианы
    theta0_rad = radians(theta0)

    # Начальные условия [x, y, vx, vy]
    y0 = np.array([0, 0, v0 * cos(theta0_rad), v0 * sin(theta0_rad)])

    # Создаем функцию правых частей с заданными параметрами
    def f(t, y):
        return projectile_motion(t, y, m, C, rho, S, g)

    # Решаем систему
    t, sol = runge_kutta_2nd_order(f, y0, (0, t_end), h)

    return t, sol


def test_runge_kutta():
    """
    Тестирование метода Рунге-Кутты на тестовой системе
    """

    def f_test(t, y):
        y1, y2 = y
        denom = np.sqrt(1 + np.exp(2 * t))
        return np.array(
            [
                -np.sin(t) / denom + y1 * (y1**2 + y2**2 - 1),
                np.cos(t) / denom + y2 * (y1**2 + y2**2 - 1),
            ]
        )

    # Точное решение
    def exact_solution(t):
        denom = np.sqrt(1 + np.exp(2 * t))
        return np.array([np.cos(t) / denom, np.sin(t) / denom])

    # Начальные условия
    y0 = exact_solution(0)

    # Интервал интегрирования
    t_span = (0, 5)

    # Шаги для исследования
    h_values = [0.1, 0.05, 0.025, 0.0125, 0.00625]
    errors = []

    for h in h_values:
        t, sol = runge_kutta_2nd_order(f_test, y0, t_span, h)
        y_exact = exact_solution(t[-1])
        error = np.max(np.abs(sol[-1] - y_exact))
        errors.append(error)

    # Построение графиков зависимости ошибки от шага
    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    plt.loglog(h_values, errors, "o-")
    plt.xlabel("Шаг h")
    plt.ylabel("Максимальная ошибка")
    plt.title("Зависимость ошибки от шага")
    plt.grid(True)

    plt.subplot(1, 2, 2)
    plt.loglog(h_values, np.array(errors) / np.array(h_values) ** 2, "o-")
    plt.xlabel("Шаг h")
    plt.ylabel("e/h^2")
    plt.title("Зависимость e/h^2 от шага")
    plt.grid(True)

    plt.tight_layout()
    plt.show()


def main():
    # Тестирование метода
    test_runge_kutta()

    # Параметры снаряда
    m = 15  # масса, кг
    C = 0.2  # коэффициент лобового сопротивления
    rho = 1.29  # плотность воздуха, кг/м^3
    S = 0.25  # площадь поперечного сечения, м^2
    g = 9.81  # ускорение свободного падения, м/с^2
    v0 = 50  # начальная скорость, м/с

    # Углы для исследования
    theta0_values = np.linspace(25, 75, 11)  # от 25 до 75 градусов с шагом 5
    ranges = []

    plt.figure(figsize=(12, 6))

    # Решаем для каждого угла и находим дальность полета
    for theta0 in theta0_values:
        t, sol = solve_projectile(v0, theta0, m, C, rho, S, g)
        x = sol[:, 0]
        y = sol[:, 1]

        # Находим точку падения (когда y становится <= 0 после взлета)
        idx = np.where(y < 0)[0]
        if len(idx) > 0:
            idx_land = idx[0]
            range_val = x[idx_land - 1]  # берем последнюю точку перед падением
        else:
            range_val = x[-1]  # если не упал за время моделирования

        ranges.append(range_val)

        # Строим траекторию до точки падения
        if theta0 in [25, 45, 75]:  # выделяем некоторые углы для наглядности
            plt.plot(x[:idx_land], y[:idx_land], label=f"{theta0:.0f}°")
        else:
            plt.plot(x[:idx_land], y[:idx_land], "--", alpha=0.3)

    plt.xlabel("Расстояние, м")
    plt.ylabel("Высота, м")
    plt.title("Траектории полета снаряда при разных углах броска")
    plt.grid(True)
    plt.legend()
    plt.axis("equal")
    plt.show()

    # График зависимости дальности от угла
    plt.figure(figsize=(10, 5))
    plt.plot(theta0_values, ranges, "o-")
    plt.xlabel("Начальный угол, градусы")
    plt.ylabel("Дальность полета, м")
    plt.title("Зависимость дальности полета от начального угла")
    plt.grid(True)
    plt.show()

    # Находим угол с максимальной дальностью
    max_range_idx = np.argmax(ranges)
    optimal_theta = theta0_values[max_range_idx]
    max_range = ranges[max_range_idx]

    print(f"Максимальная дальность полета: {max_range:.2f} м")
    print(f"Оптимальный угол: {optimal_theta:.1f}°")


if __name__ == "__main__":
    main()
