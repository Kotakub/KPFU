from scipy.optimize import linprog

c = [-8, -1, 3, 0, 0]

A_eq = [[-1, 1, 1, 2, 1], [2, 0, 1, -3, 5], [3, 0, -1, 6, 1]]
b_eq = [4, 3, 6]

bounds = [(0, None) for _ in range(5)]

result = linprog(c, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
print(result)
