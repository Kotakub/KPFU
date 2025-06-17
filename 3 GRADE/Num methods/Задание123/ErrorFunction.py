from TeylorFunction import TeylorFun
from DividedDifferencesFunction import DivDiff
from NewtonPolynomFunction import NewtonPoly
import numpy as np
from scipy.special import j0


def FindError(X, Lagr):
    n = len(X)
    error = 0.0
    for i in range(n):
        true_val = j0(X[i])  # Функция для точного вычисления J0
        error = max(error, abs(true_val - Lagr[i]))
    return error
