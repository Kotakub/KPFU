import numpy as np
import matplotlib.pyplot as plt
import math
from scipy.special import j0


def integrand(x, z):
    """Подынтегральная функция для J₀(x)"""
    return math.cos(x * math.sin(z))


def calculate_method(method, c, d, e, X, initial_N=1, max_iter=100):
    """
    Вычисляет интеграл для J₀(x) заданным методом

    Параметры:
        method: строка с названием метода
        c, d: пределы интегрирования
        e: требуемая точность
        X: массив значений x
        initial_N: начальное число разбиений
        max_iter: максимальное число итераций

    Возвращает:
        (integrals, Ns) - кортеж со значениями интегралов и количеством разбиений
    """
    integrals = []
    Ns = []

    # if method == "left":
    #     factor = 1
    # elif method == "right":
    #     factor = 1
    # elif method == "mid":
    #     factor = 3
    # elif method == "trapezoid":
    #     factor = 3
    # elif method == "simpson":
    #     factor = 15
    # elif method == "gauss":
    #     factor = 100

    for x in X:
        N = initial_N
        prev_integral = float("inf")

        for _ in range(max_iter):
            N += 1
            h = (d - c) / N
            integral = 0.0

            if method == "left":
                # Метод левых прямоугольников
                integral = h * sum(integrand(x, c + i * h) for i in range(N))
            elif method == "right":
                # Метод правых прямоугольников
                integral = h * sum(integrand(x, c + (i + 1) * h) for i in range(N))
            elif method == "mid":
                # Метод средних прямоугольников
                integral = h * sum(integrand(x, c + (i + 0.5) * h) for i in range(N))
            elif method == "trapezoid":
                # Метод трапеций
                sum_terms = integrand(x, c) + integrand(x, d)
                sum_terms += 2 * sum(integrand(x, c + i * h) for i in range(1, N))
                integral = h * sum_terms / 2
            elif method == "simpson":
                # Метод Симпсона (требует чётного N)
                if N % 2 != 0:
                    N += 1
                    continue
                sum_terms = integrand(x, c) + integrand(x, d)
                sum_terms += 4 * sum(
                    integrand(x, c + (i - 0.5) * h) for i in range(1, N + 1)
                )
                sum_terms += 2 * sum(integrand(x, c + i * h) for i in range(1, N))
                integral = h * sum_terms / 6
            elif method == "gauss":
                # Метод Гаусса с 2 узлами
                points = [c + h * (i + 0.5 * (1 - 1 / math.sqrt(3))) for i in range(N)]
                points += [c + h * (i + 0.5 * (1 + 1 / math.sqrt(3))) for i in range(N)]
                integral = h * sum(integrand(x, p) for p in points) / 2
            else:
                raise ValueError(f"Неизвестный метод: {method}")

            # Проверка точности
            if abs(prev_integral - integral) < e:
                break

            prev_integral = integral

        integrals.append(integral * (1 / math.pi))
        Ns.append(N)

    return integrals, Ns


def plot_results(X, values, method_name):
    """Визуализация результатов"""
    plt.figure(figsize=(10, 6))
    plt.plot(X, values, "bo-", label=f"Метод {method_name}")
    plt.plot(X, j0(X), "ro--", label="Точное J₀(x)")
    plt.title(f"Функция Бесселя J₀(x), метод {method_name}")
    plt.xlabel("x")
    plt.ylabel("J₀(x)")
    plt.grid(True)
    plt.legend()
    plt.show()


# Основные параметры
a = 0
b = 3
h = 0.3
E = [1e-6]
n = int((b - a) / h)

# Создаем массив значений x
X = np.linspace(a, b, n + 1)

# Доступные методы интегрирования
methods = ["left", "right", "mid", "trapezoid", "simpson", "gauss"]

# Вычисляем и визуализируем результаты для каждого метода
for e in E:
    for method in methods:
        print(f"\nВычисление методом {method}...")
        values, Ns = calculate_method(
            method=method,
            c=0.0,
            d=(math.pi),
            e=e,
            X=X,
            initial_N=1,
            max_iter=100,
        )

        # Выводим информацию о точности
        exact_values = j0(X)
        errors = [abs(v - e) for v, e in zip(values, exact_values)]
        max_error = max(errors)

        print(f"Максимальная ошибка: {max_error:.2e}")
        print(f"Количество разбиений: {max(Ns)}")

        # Строим график
        plot_results(X, values, method)
