import numpy as np


def runge_kutta_2nd_order(f, y0, t_span, h):
    t0, t_end = t_span
    t = np.arange(t0, t_end + h, h)
    n = len(t)
    y = np.zeros((n, len(y0)))
    y[0] = y0

    for i in range(n - 1):
        k1 = f(t[i], y[i])
        k2 = f(t[i] + h / 2, y[i] + h / 2 * k1)
        y[i + 1] = y[i] + h * k2

    return t, y
