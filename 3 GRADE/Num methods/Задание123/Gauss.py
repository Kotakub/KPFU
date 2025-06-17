import numpy as np
import matplotlib.pyplot as plt

from math import cos, pi, sqrt
from scipy.special import j0

from Integrand import integrand


def gauss(x, e, max_iter=200):
    N: float = 4
    prev_integral = 0.0

    for iteration in range(max_iter):
        h: float = pi / (2.0 * N)
        integral: float = 0.0

        for i in range(N):
            z_prev = i * h

            t1 = z_prev + (h / 2) * (1 - 1 / sqrt(3))
            t2 = z_prev + (h / 2) * (1 + 1 / sqrt(3))

            integral += (h / 2) * (integrand(x, t1) + integrand(x, t2))

        if iteration > 0 and (integral - prev_integral) < e:
            break

        prev_integral = integral
        N *= 2

    return integral / pi, N
