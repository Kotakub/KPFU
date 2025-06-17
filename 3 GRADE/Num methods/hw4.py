import numpy as np
import matplotlib.pyplot as plt

from math import sin, cos, atan2, radians, degrees
from RungeKutta import runge_kutta_2nd_order
from RungeKuttaTest import test_runge_kutta
from ProjectileMotion import projectile_motion
from ProjectileSolve import solve_projectile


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
    t_end = 20
    h = 0.01
    # Углы для исследования
    angle_values = np.linspace(25, 75, 11)  # от 25 до 75 градусов с шагом 5
    ranges = []

    plt.figure(figsize=(12, 6))

    # Решаем для каждого угла и находим дальность полета
    for angle in angle_values:
        t, sol = solve_projectile(v0, angle, m, C, rho, S, g, h, t_end)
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
        if angle in [25, 50, 75]:  # выделяем некоторые углы для наглядности
            plt.plot(x[:idx_land], y[:idx_land], label=f"{angle:.0f}°")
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
    plt.plot(angle_values, ranges, "o-")
    plt.xlabel("Начальный угол, градусы")
    plt.ylabel("Дальность полета, м")
    plt.title("Зависимость дальности полета от начального угла")
    plt.grid(True)
    plt.show()

    # Находим угол с максимальной дальностью
    max_range_idx = np.argmax(ranges)
    optimal_theta = angle_values[max_range_idx]
    max_range = ranges[max_range_idx]

    print(f"Максимальная дальность полета: {max_range:.2f} м")
    print(f"Оптимальный угол: {optimal_theta:.1f}°")


if __name__ == "__main__":
    main()
