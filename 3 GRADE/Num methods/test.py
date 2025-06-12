import numpy as np
import matplotlib.pyplot as plt

from math import cos, pi, sqrt
from scipy.special import j0


def integrand(t):
    return np.cos(3 * np.cos(t))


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


T = np.linspace(0, pi, 100)
Y = integrand(T)

plot_results(T, Y, "dasd")
