import numpy as np
import matplotlib.pyplot as plt

from math import sin, cos, atan2, radians
from RungeKutta import runge_kutta_2nd_order
from ProjectileMotion import projectile_motion


def solve_projectile(v0, angle, m, C, rho, S, g=9.81, h=0.01, t_end=20):
    # Преобразуем угол в радианы
    angle_rad = radians(angle)

    # Начальные условия [x, y, vx, vy]
    y0 = np.array([0, 0, v0 * cos(angle_rad), v0 * sin(angle_rad)])

    # Создаем функцию правых частей с заданными параметрами
    def f(t, y):
        return projectile_motion(t, y, m, C, rho, S, g)

    # Решаем систему
    t, sol = runge_kutta_2nd_order(f, y0, (0, t_end), h)

    return t, sol
