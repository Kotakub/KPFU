import numpy as np
import matplotlib.pyplot as plt

from math import cos, pi, sqrt
from scipy.special import j0


def integrand(x, t):
    return np.cos(x * np.cos(t)) / pi
