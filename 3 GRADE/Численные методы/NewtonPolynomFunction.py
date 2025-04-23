def NewtonPoly(X, DD, x):
    n = len(X)
    multipl = 1.0
    NP = DD[0][0] * multipl
    for i in range(1, n):
        multipl *= DD[i][0]
        NP += multipl * (x - X[i - 1])

    return NP
