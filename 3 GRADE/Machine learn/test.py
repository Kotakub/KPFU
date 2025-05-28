import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error


class GradientDescentRegressor:

    def __init__(self, learning_rate=0.01, max_iter=1000, tol=1e-4, random_state=None):
        self.learning_rate = learning_rate
        self.max_iter = max_iter
        self.tol = tol
        self.random_state = random_state
        self.weights = None
        self.train_errors = []

    def fit(self, X, y):
        # Инициализация весов
        np.random.seed(self.random_state)
        self.weights = np.random.normal(0, 0.1, size=X.shape[1])

        for iteration in range(self.max_iter):
            # Предсказание и вычисление ошибки
            y_pred = X.dot(self.weights)
            error = y_pred - y
            self.train_errors.append(mean_squared_error(y, y_pred))

            # Вычисление градиента
            gradient = X.T.dot(error) / len(y)

            # Обновление весов
            new_weights = self.weights - self.learning_rate * gradient

            # Проверка критериев остановки
            weight_diff = np.linalg.norm(new_weights - self.weights)
            grad_norm = np.linalg.norm(gradient)

            if weight_diff < self.tol or grad_norm < self.tol:
                print(f"Обучение остановлено на итерации {iteration}:")
                print(f"Норма изменения весов = {weight_diff:.6f}")
                print(f"Норма градиента = {grad_norm:.6f}")
                break

            self.weights = new_weights
        else:
            print(f"Достигнуто максимальное число итераций {self.max_iter}")

        return self

    def predict(self, X):
        return X.dot(self.weights)

    def plot_convergence(self):
        plt.figure(figsize=(10, 6))
        plt.plot(self.train_errors)
        plt.title("Сходимость градиентного спуска")
        plt.xlabel("Номер итерации")
        plt.ylabel("Ошибка (MSE)")
        plt.grid(True)
        plt.show()


# Загрузка данных California Housing
housing = fetch_california_housing()
X, y = housing.data, housing.target

# Разделение на обучающую и тестовую выборки
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Стандартизация данных
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Добавление единичного столбца для intercept
X_train_scaled = np.hstack([np.ones((X_train_scaled.shape[0], 1)), X_train_scaled])
X_test_scaled = np.hstack([np.ones((X_test_scaled.shape[0], 1)), X_test_scaled])

# Обучение модели
gd_regressor = GradientDescentRegressor(
    learning_rate=0.01, max_iter=1000, tol=1e-4, random_state=42
)
gd_regressor.fit(X_train_scaled, y_train)

# Визуализация сходимости
gd_regressor.plot_convergence()

# Оценка модели
train_pred = gd_regressor.predict(X_train_scaled)
test_pred = gd_regressor.predict(X_test_scaled)

print("\nОшибки модели:")
print(
    f"Ошибка на обучающей выборке (MSE): {mean_squared_error(y_train, train_pred):.4f}"
)
print(f"Ошибка на тестовой выборке (MSE): {mean_squared_error(y_test, test_pred):.4f}")
