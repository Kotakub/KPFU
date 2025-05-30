from TeylorFunction import TeylorFun
import numpy as np

a = 0
b = 3
h = 0.3
E = 10 ** (-6)
X = [a + round(i * h, 1) for i in range(int((b - a) / h) + 1)]  #
F = TeylorFun(X, E)
print(F)
