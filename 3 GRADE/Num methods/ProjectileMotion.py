import numpy as np

from math import sin, cos
from math import sin, cos, atan2


def projectile_motion(t, y, m, C, rho, S, g):
    x, y_pos, vx, vy = y
    v = np.sqrt(vx**2 + vy**2)
    theta = np.arctan2(vy, vx)

    k = 0.5 * C * rho * S  # коэффициент сопротивления

    ax = -k * v**2 * np.cos(theta) / m  # ускорение по x
    ay = -k * v**2 * np.sin(theta) / m - g  # ускорение по y

    return np.array([vx, vy, ax, ay])
