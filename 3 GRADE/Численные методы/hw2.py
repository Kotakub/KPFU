from TeylorFunction import TeylorFun
from DividedDifferencesFunction import DivDiff
from NewtonPolynomFunction import NewtonPoly
from ErrorFunction import FindError
import numpy as np
from scipy.special import j0

a = 0
b = 3
h = 0.3
E = 10 ** (-6)
# X = [a + round(i * h, 1) for i in range(int((b - a) / h) + 1)]  #
X = np.arange(a, b + h / 2, h)
TF = TeylorFun(X, E)
DD = DivDiff(X, TF)
Error = FindError(X, DD, a, b)

print(f"X: {X}")
print(f"Ряд Тейлора: {TF}")
print(f"Таблица разделенных разностей:")
for d in DD:
    print(d)

print(f"Макисмальная ошибка: {Error}")
print(f"Истинные значения функции: {j0(X)} ")
