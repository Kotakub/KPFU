import numpy as np
import matplotlib.pyplot as plt
import math
from math import cos, sqrt
from scipy.special import j0


def integrand(x, z):
    return cos(x * math.sin(z)) / math.pi


def calculate_method(method, c, d, e, X, NN=1, max_iter=1000):
    integral_list = []
    n_list = []
    for x in X:
        N = NN
        prev_integral = 0.0
        for iteration in range(max_iter):
            h = (d - c) / N
            integral = 0.0
            for i in range(N):

                z_prev = c + i * h
                z_i = c + (i + 1) * h
                if method == "left":
                    integral += integrand(x, z_prev)
                elif method == "right":
                    integral += integrand(x, z_i)
                elif method == "mid":
                    integral += integrand(x, (z_prev + z_i) / 2)
                elif method == "trapezoid":
                    integral += (integrand(x, z_prev) + integrand(x, z_i)) / 2
                elif method == "simpson":
                    integral += (
                        integrand(x, z_prev)
                        + 4 * integrand(x, (z_prev + z_i) / 2)
                        + integrand(x, z_i)
                    ) / 6
                elif method == "gauss":
                    integral += (
                        integrand(x, z_prev + (h / 2) * (1 - 1 / sqrt(3)))
                        + integrand(x, z_prev + (h / 2) * (1 + 1 / sqrt(3)))
                    ) / 2
                else:
                    raise ValueError("Unknown method")

            integral *= h

            if iteration > 0 and abs(prev_integral - integral) < e:
                break
            prev_integral = integral
            N *= 2

        integral_list.append(integral)
        n_list.append(N)

    return integral_list, n_list


def plot_results(X, values, name):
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
E = [1e-6]
n = int((b - a) / h)

X = np.linspace(a, b, n + 1)
methods = ["left", "right", "mid", "trapezoid", "simpson", "gauss"]

for e in E:
    for method in methods:
        result, iterations = calculate_method(
            method=method, c=0.0, d=math.pi, e=e, X=X, NN=1, max_iter=1000
        )
        print(f"Method: {method}, Iterations: {iterations}")
        plot_results(X, result, method)
