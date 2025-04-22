import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split

# Генерация данных
N = 1000
np.random.seed(42)
x = np.linspace(0, 1, N)
z = 20 * np.sin(2 * np.pi * 3 * x) + 100 * np.exp(x)
error = 10 * np.random.randn(N)
t = z + error

# Разделение данных на train, validation, test
x_train, x_temp, t_train, t_temp = train_test_split(
    x, t, test_size=0.4, random_state=42
)
x_val, x_test, t_val, t_test = train_test_split(
    x_temp, t_temp, test_size=0.5, random_state=42
)


# Базисные функции
def create_features(x):
    features = np.column_stack(
        [
            np.sin(2 * np.pi * x),
            np.cos(2 * np.pi * x),
            np.exp(x),
            np.sqrt(x),
            x,
            x**2,
            x**3,
            x**4,
            x**5,
        ]
    )
    return features


X_train = create_features(x_train)
X_val = create_features(x_val)
X_test = create_features(x_test)

# Значения lambda для перебора
lambdas = [0, 0.0001, 0.001, 0.01, 0.1, 0.5, 1, 5, 10, 50, 100, 500, 1000]

best_lambda = None
best_val_error = float("inf")
best_model = None

# Подбор lambda
for lambda_val in lambdas:
    model = Ridge(alpha=lambda_val)
    model.fit(X_train, t_train)
    t_val_pred = model.predict(X_val)
    val_error = mean_squared_error(t_val, t_val_pred)

    if val_error < best_val_error:
        best_val_error = val_error
        best_lambda = lambda_val
        best_model = model

# Оценка на тестовом наборе
t_test_pred = best_model.predict(X_test)
test_error = mean_squared_error(t_test, t_test_pred)

print(f"Лучший коэффициент регуляризации (lambda): {best_lambda}")
print(f"Ошибка на тестовом наборе: {test_error:.2f}")
print(
    "Использованные базисные функции: sin(2πx), cos(2πx), exp(x), sqrt(x), x, x^2, x^3, x^4, x^5"
)

# Визуализация
x_plot = np.linspace(0, 1, 1000)
X_plot = create_features(x_plot)
z_plot = 20 * np.sin(2 * np.pi * 3 * x_plot) + 100 * np.exp(x_plot)
t_plot_pred = best_model.predict(X_plot)

plt.figure(figsize=(10, 6))
plt.plot(x_plot, z_plot, label="Истинная функция z(x)", color="blue", linewidth=2)
plt.scatter(x, t, label="Зашумлённые данные t(x)", color="green", alpha=0.3, s=10)
plt.plot(x_plot, t_plot_pred, label="Предсказание модели", color="red", linewidth=2)
plt.xlabel("x")
plt.ylabel("Значение")
plt.title("Регрессия с регуляризацией")
plt.legend()
plt.grid()
plt.show()
