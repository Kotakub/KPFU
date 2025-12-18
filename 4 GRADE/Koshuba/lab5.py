import math

# Исходные данные
n = 5  # количество функций
b = 7  # ресурс
coef = 3


# Функция f_i(x)
def f(i, x):
    if x == 0:
        return 0
    return (1.5 + math.sin(i)) * math.log(1 + coef * x)


# -------------------------------
# 1. Таблица значений f_i(x)
# -------------------------------
f_values = [[f(i + 1, x) for x in range(b + 1)] for i in range(n)]

print("Таблица значений f_i(x):")
for i in range(n):
    print(f"f_{i+1}(x):", [round(val, 4) for val in f_values[i]])
print()

# -------------------------------
# 2. Матрица приращений
# a_ij = f_i(j) - f_i(j-1)
# -------------------------------
increments = []
for i in range(n):
    row = []
    for j in range(1, b + 1):
        row.append(f_values[i][j] - f_values[i][j - 1])
    increments.append(row)

print("Матрица приращений a_ij:")
print("      j=1      j=2      j=3      j=4      j=5      j=6      j=7")
for i in range(n):
    print(f"i={i+1} ", end="")
    for val in increments[i]:
        print(f"{val:8.4f}", end=" ")
    print()
print()

# -------------------------------
# 3. Выбор 7 наибольших приращений
# -------------------------------
all_increments = []
for i in range(n):
    for j in range(b):
        all_increments.append((increments[i][j], i, j + 1))

# Сортировка по убыванию
all_increments.sort(reverse=True, key=lambda x: x[0])

top = all_increments[:b]

print("7 наибольших приращений:")
for val, i, j in top:
    print(f"a_{i+1},{j} = {val:.4f}")
print()

# -------------------------------
# 4. Формирование оптимального x*
# -------------------------------
x_star = [0] * n
for _, i, _ in top:
    x_star[i] += 1

print("Оптимальный вектор x*:")
for i in range(n):
    print(f"x_{i+1}* = {x_star[i]}")
print(f"Проверка суммы: {sum(x_star)} = {b}")
print()

# -------------------------------
# 5. Значение целевой функции
# -------------------------------
f_star = sum(f(i + 1, x_star[i]) for i in range(n))

print("Значение целевой функции:")
print(f"f* = {f_star:.6f}")
