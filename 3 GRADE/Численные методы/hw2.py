import numpy as np
import matplotlib.pyplot as plt

from scipy.special import j0
from TeylorFunction import TeylorFun
from DividedDifferencesFunction import DivDiff
from ErrorFunction import FindError
from ChebyshevFunction import ChebyshevFunc
from scipy.interpolate import lagrange

from LagrangeFunction import LagrangeFunc

a = 0
b = 3
h = 0.3
E = 10 ** (-6)
N = int((b - a) / h)


def max_error(a, b, num_points=1000):
    # Вычисление максимальной погрешности на отрезке
    x_test = np.linspace(a, b, num_points)
    return np.max(np.abs(TeylorFun(x_test, E) - j0(x_test)))


n_range = range(2, N + 1)
uniform_errors = []
chebyshev_errors = []


X_true = np.linspace(a, b, N + 1)
Y_true = TeylorFun(np.linspace(a, b, N + 1), E)


for n in n_range:
    # Равномерные узлы
    X = np.linspace(a, b, n + 1)
    Y = TeylorFun(X, E)
    Lagr = np.array([LagrangeFunc(X, Y, x) for x in X_true])
    uniform_errors.append(np.max(np.abs(Y_true - Lagr)))

    # Узлы Чебышева
    X_cheb = ChebyshevFunc(a, b, n + 1)
    Y_cheb = TeylorFun(X_cheb, E)
    Lagr_cheb = np.array([LagrangeFunc(X_cheb, Y_cheb, x) for x in X_true])
    chebyshev_errors.append(np.max(np.abs(Y_true - Lagr_cheb)))


# Таблица значений
print("n\tРавномерные узлы\tУзлы Чебышева")
for i, n in enumerate(n_range):
    print(f"{n}\t{uniform_errors[i]:.4e}\t\t{chebyshev_errors[i]:.4e}")


# График зависимости погрешности от n
plt.figure(figsize=(10, 6))
plt.plot(n_range, uniform_errors, "b-o", label="Равномерные узлы")
plt.plot(n_range, chebyshev_errors, "r-s", label="Узлы Чебышева")
plt.xlabel("Количество узлов интерполяции (n)")
plt.ylabel("Максимальная погрешность")
plt.title(f"Зависимость погрешности интерполяции от количества узлов на [{a}, {b}]")
plt.legend()
plt.grid(True)
plt.show()
