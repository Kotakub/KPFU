import numpy as np
import matplotlib.pyplot as plt

from math import cos, pi
from scipy.special import j0


def integrand(x, t):
    return cos(x * cos(t))


def trapezoid(x, e=1e-4, max_iter=20):

    N = 4
    prev_integral = 0

    for iteration in range(max_iter):
        h = pi / N

        integral = (integrand(x, 0) + integrand(x, pi)) / 2.0

        for i in range(1, N):
            z = i * h
            integral += integrand(x, z)

        integral *= h

        if iteration > 0 and abs(integral - prev_integral) < e:
            break

        prev_integral = integral
        N *= 2

    return integral / pi


def calculate_trapezoid(X, e=1e-4):
    trapezoid_values = []

    for x in X:
        trap = trapezoid(x, e)
        trapezoid_values.append(trap)

    return trapezoid_values


def plot_results(X, trapezoid_values):
    """Визуализация результатов"""
    plt.figure(figsize=(10, 6))
    plt.plot(X, trapezoid_values, "bo-", label="Метод трапеций")
    plt.plot(X, j0(X), "ro-", label="j0")
    plt.title("Функция Бесселя J0(x), вычисленная методом трапеций")
    plt.xlabel("x")
    plt.ylabel("J0(x)")
    plt.grid(True)
    plt.legend()
    plt.show()


# Параметры задачи
a = 0
b = 3
h = 0.3
e = 1e-4

n = int((b - a) / h)
X = np.linspace(a, b, n + 1)

# Табулирование и визуализация
trapezoid_values = calculate_trapezoid(X, e)
j0_values = j0(X)

for i in range(n + 1):
    print(
        f"x = {X[i]:.1f}, trapezoid = {trapezoid_values[i]:.6f},  j0 = {trapezoid_values[i]:.6f}"
    )

plot_results(X, trapezoid_values)
