import numpy as np
import matplotlib.pyplot as plt

# Генерация данных
N = 1000
x = np.linspace(0, 1, N)
z = 20 * np.sin(2 * np.pi * 3 * x) + 100 * np.exp(x)
error = 10 * np.random.randn(N)
t = z + error
degrees = [3, 4, 5, 6]
lambdas = [0, 0.0001, 0.001, 0.01, 0.1, 0.5, 1, 5, 10, 50, 100, 500, 1000]

# Разделение данных на train (60%), validation (20%), test (20%)
np.random.seed(42)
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
def get_features(x, degree=5):
    features = []
    # Полиномы x^1, x^2, ..., x^degree
    for k in range(1, degree + 1):
        features.append(x**k)
    # Тригонометрические функции sin(2πkx), cos(2πkx)
    for k in range(1, degree + 1):
        features.append(np.sin(2 * np.pi * k * x))
    for k in range(1, degree + 1):
        features.append(np.cos(2 * np.pi * k * x))
    # Экспоненты exp(kx)
    for k in range(1, degree + 1):
        features.append(np.exp(k * x))
    # Корни sqrt(kx + 1)
    for k in range(1, degree + 1):
        features.append(np.sqrt(k * x + 1))
    return np.column_stack(features)


# Ridge-регрессия (с регуляризацией L2)
def ridge_regression(X, y, alpha=0.1):
    n_features = X.shape[1]
    I = np.eye(n_features)
    theta = np.linalg.inv(X.T @ X + alpha * I) @ X.T @ y
    return theta


# Параметры для перебора


best_mse = float("inf")
best_degree = None
best_lambda = None
best_theta = None

# Подбор параметров
for degree in degrees:
    X_train = get_features(x_train, degree)
    X_val = get_features(x_val, degree)

    for alpha in lambdas:
        theta = ridge_regression(X_train, t_train, alpha)
        t_val_pred = X_val @ theta
        mse = np.mean((t_val_pred - t_val) ** 2)

        if mse < best_mse:
            best_mse = mse
            best_degree = degree
            best_lambda = alpha
            best_theta = theta

# Оценка на тестовой выборке
X_test = get_features(x_test, best_degree)
t_test_pred = X_test @ best_theta
test_mse = np.mean((t_test_pred - t_test) ** 2)

print(f"Лучшая степень: {best_degree}")
print(f"Лучший коэффициент регуляризации (λ): {best_lambda}")
print(f"Ошибка на тестовой выборке (MSE): {test_mse}")

# Визуализация
X_all = get_features(x, best_degree)
t_pred_all = X_all @ best_theta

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
