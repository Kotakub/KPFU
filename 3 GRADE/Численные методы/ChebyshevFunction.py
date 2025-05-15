import numpy as np


def ChebyshevFunc(a, b, n):
    cheb = []
    for i in range(n):
        result = (b - a) / 2 * np.cos((2 * i + 1) * np.pi / (2 * (n + 1))) + (a + b) / 2
        cheb.append(result)

    return cheb
