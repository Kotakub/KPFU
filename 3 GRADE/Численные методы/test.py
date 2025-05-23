import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import lagrange
from scipy.special import j0


def f(x):
    # Пример функции для интерполяции (можно заменить на нужную)
    return j0(x)  # Осциллирующая затухающая функция


def uniform_nodes(a, b, n):
    """Равномерно распределенные узлы"""
    return np.linspace(a, b, n + 1)


def chebyshev_nodes(a, b, n):
    """Узлы Чебышева на отрезке [a, b]"""
    i = np.arange(n + 1)
    nodes = np.cos((2 * i + 1) * np.pi / (2 * (n + 1)))
    return 0.5 * (b - a) * nodes + 0.5 * (a + b)


def max_error(f, L, a, b, num_points=1000):
    """Вычисление максимальной погрешности на отрезке"""
    x_test = np.linspace(a, b, num_points)
    return np.max(np.abs(f(x_test) - L(x_test)))


def plot_interpolation_comparison(a=0, b=3, n=10):
    """Сравнение интерполяции с разными узлами для фиксированного n"""
    # Генерируем узлы
    xi_uniform = uniform_nodes(a, b, n)
    xi_cheb = chebyshev_nodes(a, b, n)

    # Вычисляем значения функции в узлах
    yi_uniform = f(xi_uniform)
    yi_cheb = f(xi_cheb)

    # Строим интерполяционные полиномы
    L_uniform = lagrange(xi_uniform, yi_uniform)
    L_cheb = lagrange(xi_cheb, yi_cheb)

    # Точки для построения графиков
    x_plot = np.linspace(a, b, 1000)

    # Создаем график
    plt.figure(figsize=(12, 8))

    # Исходная функция
    plt.plot(x_plot, f(x_plot), "k-", linewidth=2, label="Исходная функция f(x)")

    # Интерполяция с равномерными узлами
    plt.plot(x_plot, L_uniform(x_plot), "b--", label=f"Равномерные узлы (n={n})")
    plt.plot(xi_uniform, yi_uniform, "bo")

    # Интерполяция с узлами Чебышева
    plt.plot(x_plot, L_cheb(x_plot), "r-.", label=f"Узлы Чебышева (n={n})")
    plt.plot(xi_cheb, yi_cheb, "ro")

    # Оформление графика
    plt.xlabel("x")
    plt.ylabel("f(x)")
    plt.title(f"Сравнение интерполяции на отрезке [{a}, {b}]")
    plt.legend()
    plt.grid(True)
    plt.show()

    # Вычисляем и выводим погрешности
    error_uniform = max_error(f, L_uniform, a, b)
    error_cheb = max_error(f, L_cheb, a, b)

    print(f"Максимальная погрешность для n={n}:")
    print(f"  Равномерные узлы: {error_uniform:.4e}")
    print(f"  Узлы Чебышева:    {error_cheb:.4e}")


def plot_error_convergence(a=0, b=3, max_n=20):
    """Анализ сходимости при увеличении количества узлов"""
    ns = range(2, max_n + 1)
    uniform_errors = []
    chebyshev_errors = []

    for n in ns:
        # Равномерные узлы
        xi_uniform = uniform_nodes(a, b, n)
        yi_uniform = f(xi_uniform)
        L_uniform = lagrange(xi_uniform, yi_uniform)
        uniform_errors.append(max_error(f, L_uniform, a, b))

        # Узлы Чебышева
        xi_cheb = chebyshev_nodes(a, b, n)
        yi_cheb = f(xi_cheb)
        L_cheb = lagrange(xi_cheb, yi_cheb)
        chebyshev_errors.append(max_error(f, L_cheb, a, b))

    # График зависимости погрешности от n
    plt.figure(figsize=(10, 6))
    plt.plot(ns, uniform_errors, "b-o", label="Равномерные узлы")
    plt.plot(ns, chebyshev_errors, "r-s", label="Узлы Чебышева")
    plt.xlabel("Количество узлов интерполяции (n)")
    plt.ylabel("Максимальная погрешность")
    plt.title(f"Зависимость погрешности интерполяции от количества узлов на [{a}, {b}]")
    plt.legend()
    plt.grid(True)
    plt.yscale("log")
    plt.show()

    # Таблица значений
    print("n\tРавномерные узлы\tУзлы Чебышева")
    for i, n in enumerate(ns):
        print(f"{n}\t{uniform_errors[i]:.4e}\t\t{chebyshev_errors[i]:.4e}")


# Пример использования для отрезка [0, 3]
a, b = 0, 3

# 1. Сравнение интерполяции для конкретного n
n_example = 10  # Можно изменить для демонстрации
plot_interpolation_comparison(a, b, n_example)

# 2. Анализ сходимости при увеличении n
max_n = 20
plot_error_convergence(a, b, max_n)
