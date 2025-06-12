import numpy as np
import matplotlib.pyplot as plt

from math import cos, pi, sqrt
from scipy.special import j0

from Integrand import integrand
from LeftRectangle import left_rectangle
from RightRectangle import right_rectangle
from MidRectangle import mid_rectangle
from Trapezoid import trapezoid
from Simspon import simpson
from Gauss import gauss


def calculate_method(method, c, d, e, X, N=1, max_iter=200):

    result = []
    for x in X:
        integral: float = 0.0
        for i in range(max_iter):
            N *= 2
            h = (c - d) / N

            prev_integral: float = 0.0
            z_prev = i * h
            z_i = (i + 1) * h
            if method == "left":
                integral += integrand(x, z_prev)
            elif method == "right":
                integral += integrand(x, z_i)
            elif method == "mid":
                integral += integrand(x, (z_prev + z_i) / 2)
            elif method == "trapezoid":
                integral += (h / 2.0) * integrand(x, z_prev + z_i)
            elif method == "simpson":
                integral = (h / 6.0) * (
                    integrand(x, z_prev)
                    + 4 * integrand(x, (z_i + z_prev) / 2)
                    + integrand(x, z_i)
                )
            elif method == "gauss":
                (h / 2.0) * (
                    integrand(x, z_prev + (h / 2.0) * (1 - 1 / sqrt(3)))
                    + integrand(x, z_prev + (h / 2.0) * (1 + 1 / sqrt(3)))
                )

            if prev_integral - integral < e:
                break
        result.append(integral)
    return result


def calculate(method, X, e):
    values = []
    val_N = []
    for x in X:
        result, tmp_N = method(x, e)
        values.append(result)
        val_N.append(tmp_N)

    return values, val_N


def plot_results(X, values, name):
    """Визуализация результатов"""
    plt.figure(figsize=(10, 6))
    plt.plot(X, values, "bo-", label=f"Метод {name}")
    plt.plot(X, j0(X), "ro--", label="j0")
    plt.title(f"Функция Бесселя J0(x), вычисленная методом {name}")
    plt.xlabel("x")
    plt.ylabel("J0(x)")
    plt.grid(True)
    plt.legend()
    plt.show()


# Параметры задачи
a = 0
b = 3
h = 0.3
E = [1e-4, 1e-6]
n = int((b - a) / h)

X = np.linspace(a, b, n + 1)

for e in E:
    print(f"\nДля e = {e}\n")
    trapezoid_values, trapezoid_N = calculate(trapezoid, X, e)
    simpson_values, simpson_N = calculate(simpson, X, e)
    gauss_values, gauss_N = calculate(gauss, X, e)
    left_rectangle_values, left_rectangle_N = calculate(left_rectangle, X, e)
    right_rectangle_values, right_rectangle_N = calculate(right_rectangle, X, e)
    mid_rectangle_values, mid_rectangle_N = calculate(mid_rectangle, X, e)
    j0_values = j0(X)

    for i in range(n + 1):
        print(
            f"x = {X[i]:.1f}, "
            f"trapezoid({trapezoid_N[i]:>2}) = {trapezoid_values[i]:.6f} (err={abs(trapezoid_values[i] - j0_values[i]):.2e}),  "
            f"j0 = {j0_values[i]:.6f}"
        )
    print()
    for i in range(n + 1):
        print(
            f"x = {X[i]:.1f}, "
            f"simpson({simpson_N[i]:>2}) = {simpson_values[i]:.6f} (err={abs(simpson_values[i] - j0_values[i]):.2e}),  "
            f"j0 = {j0_values[i]:.6f}"
        )
    print()
    for i in range(n + 1):
        print(
            f"x = {X[i]:.1f}, "
            f"gauss({gauss_N[i]:>2}) = {gauss_values[i]:.6f} (err={abs(gauss_values[i] - j0_values[i]):.2e}),  "
            f"j0 = {j0_values[i]:.6f}"
        )
    print()
    for i in range(n + 1):
        print(
            f"x = {X[i]:.1f}, "
            f"left_rectangle({left_rectangle_N[i]:>2}) = {left_rectangle_values[i]:.6f} (err={abs(left_rectangle_values[i] - j0_values[i]):.2e}),  "
            f"j0 = {j0_values[i]:.6f}"
        )
    print()
    for i in range(n + 1):
        print(
            f"x = {X[i]:.1f}, "
            f"right_rectangle({right_rectangle_N[i]:>2}) = {right_rectangle_values[i]:.6f} (err={abs(right_rectangle_values[i] - j0_values[i]):.2e}),  "
            f"j0 = {j0_values[i]:.6f}"
        )
    print()
    for i in range(n + 1):
        print(
            f"x = {X[i]:.1f}, "
            f"mid_rectangle({mid_rectangle_N[i]:>2}) = {mid_rectangle_values[i]:.6f} (err={abs(mid_rectangle_values[i] - j0_values[i]):.2e}),  "
            f"j0 = {j0_values[i]:.6f}"
        )
    print()

plot_results(X, trapezoid_values, "трапеций")
plot_results(X, simpson_values, "Симпсона")
plot_results(X, gauss_values, "Гаусса")
plot_results(X, left_rectangle_values, "левых треугольников")
plot_results(X, right_rectangle_values, "правых треугольников")
plot_results(X, mid_rectangle_values, "центральных треугольников")
