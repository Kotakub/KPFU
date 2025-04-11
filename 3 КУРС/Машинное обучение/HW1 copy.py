import numpy as np
import matplotlib.pyplot as plt

# Генерация данных
N = 1000
x = np.linspace(0, 1, N)
z = 20 * np.sin(2 * np.pi * 3 * x) + 100 * np.exp(x)
error = 10 * np.random.randn(N)
t = z + error


# Функция для создания матрицы дизайна (Design Matrix)
def create_design_matrix(x, M):
    X = np.ones((len(x), M + 1))
    for m in range(1, M + 1):
        X[:, m] = x**m
    return X


# Функция для вычисления весов с помощью псевдообратной матрицы
def polynomial_regression(x, t, M):
    X = create_design_matrix(x, M)
    w = np.linalg.pinv(X) @ t  # Псевдообратная матрица Мура-Пенроза
    return w


# Функция для вычисления предсказанных значений
def predict(x, w):
    M = len(w) - 1
    X = create_design_matrix(x, M)
    return X @ w


# Функция для вычисления ошибки
def calculate_error(x, t, w):
    predictions = predict(x, w)
    return np.mean((predictions - t) ** 2)


# Построение графиков для разных M
M_values = [1, 8, 100]
plt.figure(figsize=(18, 6))

for i, M in enumerate(M_values):
    plt.subplot(1, 3, i + 1)
    w = polynomial_regression(x, t, M)
    y_pred = predict(x, w)

    plt.plot(x, z, "g-", label="Истинная функция z(x)")
    plt.scatter(x, t, s=1, c="b", alpha=0.3, label="Данные с шумом t(x)")
    plt.plot(x, y_pred, "r-", label=f"Предсказание (M={M})")
    plt.title(f"Полиномиальная регрессия (M={M})")
    plt.xlabel("x")
    plt.ylabel("y")
    plt.legend()
    plt.grid(True)

plt.tight_layout()
plt.show()

# Построение графика ошибки в зависимости от M
M_range = np.arange(1, 101)
errors = []

for M in M_range:
    w = polynomial_regression(x, t, M)
    errors.append(calculate_error(x, t, w))

plt.figure(figsize=(10, 6))
plt.plot(M_range, errors, "b-")
plt.title("Зависимость ошибки E(w) от степени полинома M")
plt.xlabel("Степень полинома M")
plt.ylabel("Ошибка E(w)")
plt.grid(True)
plt.show()
