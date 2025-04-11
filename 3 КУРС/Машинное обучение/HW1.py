import numpy as np
import matplotlib.pyplot as plt


# Функция для создания матрицы плана
def create_plan_matrix(x, M):
    F = np.ones((len(x), M + 1))
    tmpX = 1
    for m in range(1, M + 1):
        tmpX *= x
        F[:, m] = tmpX
    return F


# Функция для вычисления весов
def find_weights(t, F):
    return np.linalg.pinv(F) @ t  # Псевдообратная матрица Мура-Пенроза


# Функция для вычисления предсказанных значений
def predict(x, w):
    M = len(w) - 1
    F = create_plan_matrix(x, M)
    return F @ w


# Функция для вычисления ошибки
def calculate_error(x, t, w):
    predictions = predict(x, w)
    return np.mean((predictions - t) ** 2)


# Генерация данных
N = 1000
x = np.linspace(0, 1, N)
z = 20 * np.sin(2 * np.pi * 3 * x) + 100 * np.exp(x)
error = 10 * np.random.randn(N)
t = z + error
M_values = [1, 8, 100]


plt.figure()
for i, M in enumerate(M_values):
    F = create_plan_matrix(x, M)
    w = find_weights(t, F)
    y_pred = predict(x, w)

    plt.subplot(2, 2, i + 1)
    plt.plot(x, z, "g-", label="Истинная функция z(x)")
    plt.scatter(x, t, s=1, c="b", alpha=0.3, label="Данные с шумом t(x)")
    plt.plot(x, y_pred, "r-", label=f"Предсказание (M={M})")
    plt.title(f"Полиномиальная регрессия (M={M})")
    plt.xlabel("x")
    plt.ylabel("y")
    plt.legend()
    plt.grid(True)


# Построение графика ошибки в зависимости от M
M_range = np.arange(1, 101)
errors = []

for M in M_range:
    F = create_plan_matrix(x, M)
    w = find_weights(t, F)
    errors.append(calculate_error(x, t, w))

plt.subplot(2, 2, len(M_values) + 1)
plt.plot(M_range, errors, "b-")
plt.title("Зависимость ошибки E(w) от степени полинома M")
plt.xlabel("Степень полинома M")
plt.ylabel("Ошибка E(w)")
plt.grid(True)
plt.tight_layout()
plt.show()
