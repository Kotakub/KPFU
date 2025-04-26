import numpy as np
import matplotlib.pyplot as plt
import random

# Генерация данных
N = 1000
x = np.linspace(0, 1, N)
z = 20 * np.sin(2 * np.pi * 3 * x) + 100 * np.exp(x)
error = 10 * np.random.randn(N)
t = z + error
M_val = [1, 8, 100]
lambdas = [0, 0.0001, 0.001, 0.01, 0.1, 0.5, 1, 5, 10, 50, 100, 500, 1000]
type = random.randint(0, 4)

# Разделение данных на train (60%), validation (20%), test (20%)
indices = np.random.permutation(N)
train_size = int(0.6 * N)
val_size = int(0.2 * N)
test_size = int(0.2 * N)

train_indices = indices[:train_size]
val_indices = indices[train_size : train_size + val_size]
test_indices = indices[train_size + test_size :]

x_train, t_train = x[train_indices], t[train_indices]
x_val, t_val = x[val_indices], t[val_indices]
x_test, t_test = x[test_indices], t[test_indices]


# Базисные функции
def get_plan_matrix(x, M=5, type=0):
    F = np.ones((len(x), M + 1))
    tmpX = 1
    # 0 - полином, 1 - sin, 2 - cos, 3 - exp, 4 - sqrt
    for m in range(1, M + 1):
        match type:
            case 0:
                tmpX *= x
                F[:, m] = tmpX
            case 1:
                F[:, m] = np.sin(np.pi * x * m)
            case 2:
                F[:, m] = np.cos(np.pi * x * m)
            case 3:
                F[:, m] = np.exp(x * m)
            case 4:
                F[:, m] = np.sqrt(x * m + 1e-6)
    return F


# Ridge-регрессия
def ridge_regression(F, t, alpha=0.1):
    F_size = F.shape[1]
    I = np.eye(F_size)
    w = np.linalg.inv(F.T @ F + alpha * I) @ F.T @ t
    return w


best_mse = float("inf")
best_M = None
best_lambda = None
best_w = None

# Подбор параметров
for M in M_val:
    F_train = get_plan_matrix(x_train, M, type)
    F_val = get_plan_matrix(x_val, M, type)

    for alpha in lambdas:
        w = ridge_regression(F_train, t_train, alpha)
        mse = np.mean((F_val @ w - t_val) ** 2)
        if mse < best_mse:
            best_mse = mse
            best_M = M
            best_lambda = alpha
            best_w = w

# Оценка на тестовой выборке
F_test = get_plan_matrix(x_test, best_M, type)
test_mse = np.mean((F_test @ best_w - t_test) ** 2)

print(f"Лучшая степень: {best_M}")
print(f"Лучший коэффициент регуляризации (λ): {best_lambda}")
print(f"Ошибка на тестовой выборке (MSE): {test_mse}")

# Визуализация
F_all = get_plan_matrix(x, best_M, type)
t_pred_all = F_all @ best_w

plt.figure(figsize=(10, 6))
plt.scatter(x, t, s=1, label="Зашумленные данные (t)", color="lightgray")
plt.plot(x, z, label="Истинная функция (z)", linewidth=2, color="blue")
plt.plot(x, t_pred_all, label="Предсказание модели", linewidth=2, color="red")
plt.xlabel("x")
plt.ylabel("y")
plt.legend()
plt.title("Ridge-регрессия с подобранными параметрами")
plt.grid(True)
plt.show()
