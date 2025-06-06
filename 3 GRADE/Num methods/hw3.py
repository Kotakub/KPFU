import numpy as np
from scipy.special import j0
from tabulate import tabulate


# Определяем функцию для интегрирования (ядро интеграла Бесселя)
def integrand(t, x):
    return np.cos(x * np.sin(t)) / np.pi


# Методы численного интегрирования
def left_rectangle(f, a, b, N, x):
    h = (b - a) / N
    integral = 0.0
    for i in range(N):
        integral += f(a + i * h, x)
    return integral * h


def right_rectangle(f, a, b, N, x):
    h = (b - a) / N
    integral = 0.0
    for i in range(1, N + 1):
        integral += f(a + i * h, x)
    return integral * h


def midpoint_rectangle(f, a, b, N, x):
    h = (b - a) / N
    integral = 0.0
    for i in range(N):
        integral += f(a + (i + 0.5) * h, x)
    return integral * h


def trapezoidal(f, a, b, N, x):
    h = (b - a) / N
    integral = 0.5 * (f(a, x) + f(b, x))
    for i in range(1, N):
        integral += f(a + i * h, x)
    return integral * h


def simpson(f, a, b, N, x):
    if N % 2 != 0:
        N += 1  # Simpson's rule requires even number of intervals
    h = (b - a) / N
    integral = f(a, x) + f(b, x)
    for i in range(1, N):
        if i % 2 == 0:
            integral += 2 * f(a + i * h, x)
        else:
            integral += 4 * f(a + i * h, x)
    return integral * h / 3


def gauss_quadrature(f, a, b, N, x):
    h = (b - a) / N
    integral = 0.0
    sqrt3 = 1 / np.sqrt(3)
    for i in range(N):
        z1 = a + i * h + h / 2 * (1 - sqrt3)
        z2 = a + i * h + h / 2 * (1 + sqrt3)
        integral += f(z1, x) + f(z2, x)
    return integral * h / 2


# Функция для вычисления интеграла с заданной точностью
def compute_integral(method, f, a, b, x, e=1e-4, max_iter=20):
    N = 1
    integral_prev = method(f, a, b, N, x)

    for _ in range(max_iter):
        N *= 2
        integral_curr = method(f, a, b, N, x)

        if abs(integral_curr - integral_prev) < e:
            return integral_curr, N

        integral_prev = integral_curr

    print(f"Warning: Precision not reached after {max_iter} iterations for x={x}")
    return integral_curr, N


a = 0
b = 3
h = 0.3
E = [1e-4, 1e-6]  # Требуемые точности
N = int((b - a) / h)

x_values = np.linspace(a, b, N + 1)


# Создаем словарь методов
methods = {
    "Левые прямоугольники": left_rectangle,
    "Правые прямоугольники": right_rectangle,
    "Средние прямоугольники": midpoint_rectangle,
    "Трапеции": trapezoidal,
    "Симпсона": simpson,
    "Гаусса": gauss_quadrature,
}

# Вычисляем "точные" значения с помощью scipy
exact_values = [j0(x) for x in x_values]

for e in E:
    print(f"\nРезультаты для ε = {e}")

    # Создаем таблицы для каждого метода
    for method_name, method in methods.items():
        print(f"\nМетод: {method_name}")

        table = []
        headers = ["x", "S(x)", "N", "error"]

        for i, x in enumerate(x_values):
            integral, N = compute_integral(method, integrand, a, b, x, e)
            error = abs(integral - exact_values[i])
            table.append([x, integral, N, error])

        print(tabulate(table, headers=headers, floatfmt=".8f"))

    # Таблица сравнения ошибок для разных методов
    print("\nСравнение ошибок для разных методов:")

    comparison_table = []
    comparison_headers = [
        "x",
        "Лев.прям.",
        "Прав.прям.",
        "Ср.прям.",
        "Трапеции",
        "Симпсона",
        "Гаусса",
    ]

    for i, x in enumerate(x_values):
        row = [x]
        for method_name, method in methods.items():
            integral, _ = compute_integral(method, integrand, a, b, x, e)
            error = abs(integral - exact_values[i])
            row.append(f"{error:.2e}")
        comparison_table.append(row)

    print(tabulate(comparison_table, headers=comparison_headers))
