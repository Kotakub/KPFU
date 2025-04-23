from TeylorFunction import TeylorFun
from DividedDifferencesFunction import DivDiff
from NewtonPolynomFunction import NewtonPoly
import numpy as np
from scipy.special import j0


def FindError(X, DD, a, b):
    error = 0.0
    for x in X:
        true_val = j0(x)  # Функция для точного вычисления J0
        NP = NewtonPoly(X, DD, x)
        error = max(error, abs(true_val - NP))
    return error
