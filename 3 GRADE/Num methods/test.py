import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import lagrange
from scipy.special import j0


a = 0
b = 3
h = 0.3
E = [1e-4, 1e-6]  # Требуемые точности
N = int((b - a) / h)

X = np.linspace(a, b, N + 1)
Y = j0(X)


plt.figure(figsize=(12, 6))
plt.plot(X, Y, "k-", linewidth=2, label="Точное значение (scipy.j0)")
plt.show()
