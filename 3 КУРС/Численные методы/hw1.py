from TeylorFunction import TeylorFun
import numpy as np

a = 0
b = 3
h = 0.3
E = 10 ** (-6)
X = np.linspace(a, b, int((b - a) / h) + 1)
print(TeylorFun(X, E))
