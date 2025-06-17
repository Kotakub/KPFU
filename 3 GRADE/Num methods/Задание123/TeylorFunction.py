import numpy as np


def TeylorFun(X, E):
    Y_row = []
    for x in X:
        y: float = 0.0
        n: int = 0

        summa: float = 1.0
        factorial: float = 1.0
        part1: float = 1.0
        part2: float = 1.0
        while abs(summa) > E:
            summa = (part1 * part2) / factorial**2
            y += summa
            n += 1
            part1 *= -1
            part2 *= x**2 / 4
            factorial *= n
        # Y_row.append([round(y, 4), n])
        Y_row.append(y)

    return np.array(Y_row)
