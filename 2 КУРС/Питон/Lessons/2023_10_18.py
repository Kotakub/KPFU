def str_row(row):
    return [str(n) for n in row]


def str_mas(mas):
    return [str_row(row) for row in mas]


def my_ljust1(s, width):
    return s + (width - len(s)) * ' '


def my_ljust2(s, width, fillchar):
    return s + (width - len(s)) * fillchar


def Pascal_Triangle(n):
    P = [[1]]
    for i in range(1, n):
        P.append([1])

        for j in range(1,i):
            P[i].append(P[i-1][j-1] + P[i-1][j])

        P[i].append(1)
    return P


mas = [[1, 202, 3, 4], [5678, 90, 0, 1]]
str_m = str_mas(mas)

for i in range(len(mas[0])):
    max_len = 0
    for row in str_m:
        max_len = max(max_len, len(row[i]))
    for row in str_m:
        # row[i] = row[i].ljust(max_len)
        row[i] = my_ljust1(row[i], max_len)

for row in str_m:
    print(' '.join(row))



n = 7

P = Pascal_Triangle(n) #Создание треуголтника паская

str_P = [' '.join(row) for row in str_mas(P)] ##Перевод всех значений в str и объединение в строки

for row in str_P:
    row = row.center(len(str_P[n-1]))
    print(row)
