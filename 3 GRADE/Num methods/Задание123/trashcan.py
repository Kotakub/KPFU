import numpy as np
import matplotlib.pyplot as plt
import math
from scipy.special import j0


def integrand(x, z):
    """Подынтегральная функция для J₀(x)"""
    return math.cos(x * math.sin(z)) / math.pi


def compute_integral(method, x, c, d, N):
    """Вычисляет интеграл для конкретного метода"""
    h = (d - c) / N
    if method == "left_rect":
        return h * sum(integrand(x, c + i * h) for i in range(N))
    elif method == "right_rect":
        return h * sum(integrand(x, c + (i + 1) * h) for i in range(N))
    elif method == "mid_rect":
        return h * sum(integrand(x, c + (i + 0.5) * h) for i in range(N))
    elif method == "trapezoid":
        return (h / 2) * (
            integrand(x, c)
            + integrand(x, d)
            + 2 * sum(integrand(x, c + i * h) for i in range(1, N))
        )
    elif method == "simpson":
        if N % 2 != 0:
            N += 1  # Метод Симпсона требует чётного N
        return (h / 3) * (
            integrand(x, c)
            + integrand(x, d)
            + 4 * sum(integrand(x, c + (i - 0.5) * h) for i in range(1, N + 1))
            + 2 * sum(integrand(x, c + i * h) for i in range(1, N))
        )
    elif method == "gauss":
        points = [(1 - 1 / math.sqrt(3)) / 2, (1 + 1 / math.sqrt(3)) / 2]
        return (
            h * sum(integrand(x, c + (i + p) * h) for i in range(N) for p in points) / 2
        )


def calculate_method(method, c, d, e, X, max_iter=20):
    """Вычисляет интеграл с адаптивным выбором N"""
    # Параметры методов (порядок сходимости и начальное N)
    params = {
        "left_rect": {"order": 1, "init_N": 16},
        "right_rect": {"order": 1, "init_N": 16},
        "mid_rect": {"order": 2, "init_N": 8},
        "trapezoid": {"order": 2, "init_N": 8},
        "simpson": {"order": 4, "init_N": 4},
        "gauss": {"order": 4, "init_N": 2},
    }

    integrals = []
    all_N = []
    exact = j0(X)

    for x in X:
        N = params[method]["init_N"]
        prev_integral = float("inf")
        converged = False

        for _ in range(max_iter):
            integral = compute_integral(method, x, c, d, N)

            # Оценка погрешности по Рунге
            if _ > 0:
                error_estimate = abs(integral - prev_integral) / (
                    2 ** params[method]["order"] - 1
                )
                if error_estimate < e:
                    converged = True
                    break

            prev_integral = integral
            N *= 2  # Удваиваем число разбиений

        if not converged:
            print(f"Предупреждение: метод {method} не сошёлся для x={x:.2f} при N={N}")

        integrals.append(integral)
        all_N.append(N)
        print(
            f"x = {x:.2f}, N = {N:4d}, J₀(x) ≈ {integral:.8f}, Ошибка: {abs(integral - j0(x)):.2e}"
        )

    return integrals, all_N


def plot_comparison(X, methods_data):
    """Сравнительная визуализация всех методов"""
    plt.figure(figsize=(12, 8))

    exact = j0(X)
    plt.plot(X, exact, "k-", linewidth=2, label="Точное J₀(x)")

    colors = ["r", "g", "b", "m", "c", "orange"]
    for (method, values, Ns), color in zip(methods_data, colors):
        plt.plot(X, values, "--", color=color, label=f"{method} (N={np.mean(Ns):.1f})")

    plt.xlabel("x")
    plt.ylabel("J₀(x)")
    plt.title("Сравнение методов численного интегрирования")
    plt.legend()
    plt.grid(True)
    plt.show()


# Параметры расчета
a, b = 0, 3
h_step = 0.3
e = 1e-6
X = np.linspace(a, b, int((b - a) / h_step) + 1)
methods = ["left_rect", "right_rect", "mid_rect", "trapezoid", "simpson", "gauss"]

# Запуск для всех методов
methods_data = []
for method in methods:
    print(f"\n{'='*50}\nМетод: {method}\n{'='*50}")
    values, Ns = calculate_method(method, 0.0, math.pi, e, X)
    methods_data.append((method, values, Ns))

plot_comparison(X, methods_data)

# Дополнительная аналитика
print("\nСравнительная таблица методов:")
print(
    "{:<10} {:<12} {:<12} {:<12}".format("Метод", "Ср. N", "Макс. ошибка", "Отн. время")
)
for (method, values, Ns), color in zip(
    methods_data, ["r", "g", "b", "m", "c", "orange"]
):
    exact = j0(X)
    errors = np.abs(values - exact)
    time_ratio = np.mean(Ns) / min(np.mean(n[2]) for n in methods_data)
    print(
        "{:<10} {:<12.1f} {:<12.2e} {:<12.2f}".format(
            method, np.mean(Ns), np.max(errors), time_ratio
        )
    )
