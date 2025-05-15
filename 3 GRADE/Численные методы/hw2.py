from TeylorFunction import TeylorFun
from DividedDifferencesFunction import DivDiff
from ErrorFunction import FindError
from ChebyshevFunction import ChebyshevFunc
from LagrangeFunction import LagrangeFunc
import numpy as np
from scipy.special import j0


a = 0
b = 3
h = 0.3
E = 10 ** (-6)
n = int((b - a) / h)

X = np.linspace(a, b, n)
Cheb_X = sorted(ChebyshevFunc(a, b, n))

TF_X = TeylorFun(X, E)
TF_Cheb = TeylorFun(Cheb_X, E)

Lagrange = LagrangeFunc(X, Cheb_X, TF_X, n)
Lagrange_Cheb = LagrangeFunc(X, Cheb_X, TF_Cheb, n)

Error = FindError(X, Lagrange, n)
Error_Cheb = FindError(X, Lagrange_Cheb, n)

print(f"n: {n}")

print(f"X: \n{X}, {len(X)}\n")
print(f"Корни Чебышева: \n{Cheb_X}, {len(Cheb_X)}\n")

print(f"Ряд Тейлора для X: \n{TF_X}, {len(TF_X)}\n")
print(f"Ряд Тейлора для Cheb_X: \n{TF_Cheb}, {len(TF_Cheb)}\n")

print(f"Значения Лагранжа: \n{Lagrange}\n")
print(f"Значения Лагранжа для Чебышева: \n{Lagrange_Cheb}\n")

print(f"Макисмальная ошибка:\n{Error}\n")
print(f"Макисмальная ошибка для Чебышева:\n {Error_Cheb}\n")

print(f"Истинные значения функции: \n{j0(X)} ")


# print(f"Таблица разделенных разностей:")
# for d in DD:
# print(d)
