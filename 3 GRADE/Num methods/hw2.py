import numpy as np
import matplotlib.pyplot as plt

from scipy.special import j0
from TeylorFunction import TeylorFun
from ChebyshevFunction import ChebyshevFunc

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


X_true = np.linspace(a, b, N + 1)
Y_true = TeylorFun(X_true, E)

nn = 60

n_range = range(2, nn + 1)
uniform_errors = []
chebyshev_errors = []


for n in n_range:
    # Равномерные узлы
    X = np.linspace(a, b, n + 1)
    Y = TeylorFun(X, E)
    print(X)
    print(X_true)
    Lagr = np.array([LagrangeFunc(X, Y, x) for x in X_true])
    print(Lagr)
    print(Y_true)
    uniform_errors.append(np.max(np.abs(Y_true - Lagr)))

    # Узлы Чебышева
    X_cheb = ChebyshevFunc(a, b, n + 1)
    Y_cheb = TeylorFun(X_cheb, E)
    Lagr_cheb = np.array([LagrangeFunc(X_cheb, Y_cheb, x) for x in X_true])
    chebyshev_errors.append(np.max(np.abs(Y_true - Lagr_cheb)))


# График зависимости погрешности от n
plt.figure(figsize=(10, 6))
plt.plot(n_range, uniform_errors, "b-o", label="Равномерные узлы")
plt.plot(n_range, chebyshev_errors, "r-s", label="Узлы Чебышева")
plt.xlabel("Степень полинома (n)")
plt.ylabel("Максимальная погрешность")
plt.title(f"Зависимость погрешности интерполяции от количества узлов на [{a}, {b}]")
plt.legend()
plt.grid(True)
# plt.yscale("log")
plt.show()
