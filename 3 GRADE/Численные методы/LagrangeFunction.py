import numpy as np


def LagrangeFunc(X, Y, x):
    Lagr = []

    result = 0.0
    n = len(X)
    for i in range(n):
        term = Y[i]
        for j in range(n):
            if i != j:
                term *= (x - X[j]) / (X[i] - X[j])
        result += term

    return result
