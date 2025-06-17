import numpy as np
import matplotlib.pyplot as plt

from math import cos, pi, sqrt

from Integrand import integrand


def mid_rectangle(x, e, max_iter=200):
    N: float = 4
    prev_integral = 0.0

    for iteration in range(max_iter):
        h: float = pi / (2 * N)
        integral = 0.0

        for i in range(N):
            z_prev = i * h
            z_i = (i + 1) * h
            z_mid = (z_prev + z_i) / 2.0
            integral += integrand(x, z_mid)

        integral *= h

        if iteration > 0 and (integral - prev_integral) < e:
            break

        prev_integral = integral
        N *= 2

    return integral / pi, N
