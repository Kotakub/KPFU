import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split

# Генерация данных
N = 1000
x = np.linspace(0, 1, N)
z = 20 * np.sin(2 * np.pi * 3 * x) + 100 * np.exp(x)
error = 10 * np.random.randn(N)
t = z + error
lambdas = [0, 0.0001, 0.001, 0.01, 0.1, 0.5, 1, 5, 10, 50, 100, 500, 1000]
M_values = [3, 4, 5, 6]


# Разделение данных на train, validation, test
x_train, x_temp, t_train, t_temp = train_test_split(
    x, t, test_size=0.4, random_state=42
)
x_val, x_test, t_val, t_test = train_test_split(
    x_temp, t_temp, test_size=0.5, random_state=42
)


# Возможные базисные функции
def basis_functions(x, degree=5):
    features = np.column_stack(
        [np.sin(2 * np.pi * k * x) for k in range(1, degree)]
        + [np.cos(2 * np.pi * k * x) for k in range(1, degree)]
        + [x**k for k in range(1, degree)]
        + [np.exp(k * x) for k in range(1, degree)]
        + [np.sqrt(k * x + 1) for k in range(1, degree)]
    )
    return features


best_mse = float("inf")
best_lambda = None
best_degree = None
best_model = None

# Подбор параметров
for degree in M_values:
    X_train = basis_functions(x_train, degree)
    X_val = basis_functions(x_val, degree)
    print(X_train)
    for alpha in lambdas:
        model = Ridge(alpha=alpha)
        model.fit(X_train, t_train)

        t_val_pred = model.predict(X_val)
        mse = mean_squared_error(t_val, t_val_pred)

        if mse < best_mse:
            best_mse = mse
            best_lambda = alpha
            best_degree = degree
            best_model = model

# Оценка на тестовой выборке
X_test = basis_functions(x_test, best_degree)
t_test_pred = best_model.predict(X_test)
test_mse = mean_squared_error(t_test, t_test_pred)

print(f"Лучший коэффициент регуляризации (λ): {best_lambda}")
print(f"Лучшая степень/набор базисных функций: {best_degree}")
print(f"Ошибка на тестовой выборке (MSE): {test_mse}")

# Визуализация
X_all = basis_functions(x, best_degree)
t_pred_all = best_model.predict(X_all)

plt.figure(figsize=(10, 6))
plt.scatter(x, t, s=1, label="Зашумленные данные (t)", color="lightgray")
plt.plot(x, z, label="Истинная функция (z)", linewidth=2, color="blue")
plt.plot(x, t_pred_all, label="Предсказание модели", linewidth=2, color="red")
plt.xlabel("x")
plt.ylabel("y")
plt.legend()
plt.title("Регрессия с регуляризацией")
plt.grid(True)
plt.show()
