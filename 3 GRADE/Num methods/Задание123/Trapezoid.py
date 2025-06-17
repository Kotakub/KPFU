import numpy as np
import matplotlib.pyplot as plt

from math import cos, pi, sqrt
from scipy.special import j0
from Integrand import integrand


def trapezoid(x, e, max_iter=200):

    N: float = 4
    prev_integral = 0.0

    for iteration in range(max_iter):
        h: float = pi / (2 * N)

        integral: float = (integrand(x, 0) + integrand(x, pi / 2)) / 2.0

        for i in range(1, N):
            z = i * h
            integral += integrand(x, z)

        integral *= h

        if iteration > 0 and (integral - prev_integral) < e:
            break

        prev_integral = integral
        N *= 2

    return integral / pi, N
