def LagrangeFunc(X, Cheb_X, TF_Cheb, n):
    result: float = 0.0
    for i in range(n):
        TT = 1.0
        for j in range(n):
            if i != j:
                TT *= (X - Cheb_X[j]) / (Cheb_X[i] - Cheb_X[j])
        result += TT * TF_Cheb[i][0]
    return result
