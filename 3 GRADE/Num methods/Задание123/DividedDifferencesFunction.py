def DivDiff(X, f):
    n = len(X)
    DD = [[0.0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        DD[i][0] = f[i][0]

    for k in range(1, n + 1):
        for i in range(n - k):
            DD[i][k] = round((DD[i + 1][k - 1] - DD[i][k - 1]) / (X[i + k] - X[i]), 4)

    return DD
