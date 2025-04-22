import numpy as np


def TeylorFun(X, E):
    Y_row = []
    for x in X:
        y = 0
        n = 0

        summa = 1
        factorial = 1
        part1 = 1
        part2 = 1
        while summa > E:
            summa = (part1 * part2) / factorial**2
            y += summa
            n += 1
            part1 *= -1
            part2 *= (x**2) / 4
            factorial *= n
        Y_row.append([y, n])
    return Y_row
