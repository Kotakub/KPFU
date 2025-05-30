import numpy as np


def ChebyshevFunc(a, b, n):
    i = np.arange(n + 1)
    cheb = np.cos((2 * i + 1) * np.pi / (2 * (n + 1)))
    return np.sort(0.5 * (b - a) * cheb + 0.5 * (a + b))
