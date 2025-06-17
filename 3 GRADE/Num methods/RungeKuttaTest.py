import numpy as np
import matplotlib.pyplot as plt

from math import sin, cos, atan2, radians, degrees
from RungeKutta import runge_kutta_2nd_order
from ProjectileMotion import projectile_motion
from ProjectileSolve import solve_projectile


def test_runge_kutta():
    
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
