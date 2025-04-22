def divided_differences(x, f):
    n = len(x)
    F = [[0.0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        F[i][0] = f[i][0]

    for j in range(1, n):
        for i in range(n - j):
            F[i][j] = round((F[i + 1][j - 1] - F[i][j - 1]) / (x[i + j] - x[i]), 4)

    return F
