from TeylorFunction import TeylorFun
from DividedDifferences import divided_differences
import numpy as np

a = 0
b = 3
h = 0.3
E = 10 ** (-6)
X = [a + round(i * h, 1) for i in range(int((b - a) / h) + 1)]  #
# X = np.arange(a, b + 0.1, 0.3)
F = TeylorFun(X, E)
print(X)
print(F)
print(divided_differences(X, F))
