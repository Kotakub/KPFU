import numpy as np
import matplotlib.pyplot as plt

from math import cos, pi, sqrt
from scipy.special import j0

from Integrand import integrand


def simpson(x, e, max_iter=200):
    N: float = 4
    prev_integral = 0.0

    for iteration in range(max_iter):
        h: float = pi / (2 * N)
        integral: float = integrand(x, 0) + integrand(x, pi / 2)

        for i in range(1, N):
            z_prev = (i - 1) * h
            z_i = i * h
            z_avg = (z_prev + z_i) / 2

            if i % 2 == 1:
                integral += 4 * integrand(x, z_avg)
            else:
                integral += 2 * integrand(x, z_i)

        integral *= h / 3

        if iteration > 0 and (integral - prev_integral) < e:
            break

        prev_integral = integral
        N *= 2

    return integral / pi, N
