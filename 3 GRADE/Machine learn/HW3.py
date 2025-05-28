import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error

learning_rate = 0.01
max_iteration = 1000
tol = 1e-4
train_errors = []


# Загрузка данных
california = fetch_california_housing()
X, y = california.data, california.target

# Разделение на выборки
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42
)


# Не использовать стандартные функции
# Стандартизация
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)


X_train_scaled = np.hstack([np.ones((X_train_scaled.shape[0], 1)), X_train_scaled])
X_test_scaled = np.hstack([np.ones((X_test_scaled.shape[0], 1)), X_test_scaled])


weights = np.random.normal(0, 0.1, size=X_train_scaled.shape[1])

# Обучение модели
for iteration in range(max_iteration):

    y_pred = X_train_scaled.dot(weights)
    error = y_pred - y_train
    train_errors.append(mean_squared_error(y_train, y_pred))

    gradient = X_train_scaled.T.dot(error) / len(y_train)

    new_weights = weights - learning_rate * gradient

    weight_diff = np.linalg.norm(new_weights - weights)
    grad_norm = np.linalg.norm(gradient)

    if weight_diff < tol or grad_norm < tol:
        print(f"Обучение остановлено на итерации {iteration}:")
        print(f"Норма изменения весов = {weight_diff:.6f}")
        print(f"Норма градиента = {grad_norm:.6f}")
        break

    weights = new_weights


train_pred = X_train_scaled.dot(weights)
test_pred = X_test_scaled.dot(weights)


plt.figure(figsize=(10, 6))
plt.plot(train_errors)
plt.title("Сходимость градиентного спуска")
plt.xlabel("Номер итерации")
plt.ylabel("Ошибка (MSE)")
plt.grid(True)
plt.show()
