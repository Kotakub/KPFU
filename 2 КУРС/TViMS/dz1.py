import csv
import math
import statistics
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import math
import numpy as np
import PIL
from PIL import Image, ImageDraw, ImageFont
from math import sqrt

def disp(X,MW,N):
    tmpS = 0
    for i in X:
        tmpS += (i - MW) ** 2
    return tmpS/N
def CoAs(X,MW,N,D):
    tmpS = 0
    for i in X:
        tmpS += (i - MW) ** 3
    return tmpS/(N*(D**(3/2)))
def med(X,N):
    if (N-1) % 2 == 0:
        return X[(N-1)/2]
    else:
        return (X[(N-1)//2] + X[(N-1)//2 + 1])/2
def quart(X,N,Q1,Q2):
    q = Q1/Q2
    if ((N-1)*Q1) % Q2 == 0:
        return X[(N-1)*q]
    else:
        return (X[((N-1)*Q1)//Q2] + X[((N-1)*Q1)//Q2 + 1])/2
def moda(X,N):
    d = {}
    maxx = 0
    k = 0
    tmp = 0
    for x in X:
        d[x] = d.get(x,0) + 1
        maxx = max(d[x],maxx)

    for (x,y) in d.items():
        if y == maxx:
            k += 1
            tmp += x
    return tmp/k
def calc(data):
    n=len(data) # 10000 счет
    niu=0.0 # niu означает среднее значение, которое является ожиданием.
    niu2=0.0 # niu2 означает среднее квадрата
    niu3=0.0 # niu3 представляет собой среднее значение третьей степени
    for a in data:
        niu += a
        niu2 += a**2
        niu3 += a**3
    niu /= n
    niu2 /= n
    niu3 /= n
    sigma = math.sqrt(niu2 - niu*niu)
    return [niu,sigma,niu3]
def kurt(data):
    [niu, sigma, niu3] = calc(data)
    n = len(data)
    niu4 = 0.0  # niu4 Вычислить числитель формулы расчета эксцесса
    for a in data:
        a -= niu
        niu4 += a ** 4
    niu4 /= n

    skew = (niu3 - 3 * niu * sigma ** 2 - niu ** 3) / (sigma ** 3)  # Формула расчета асимметрии
    kurt = niu4 / (
                sigma ** 4)  # Формула расчета эксцесса: приведенный ниже квадрат дисперсии представляет собой четвертую степень стандартного отклонения.
    return kurt



LIST_X = []



with open('r1z1.csv', newline='') as csvfile:
    r1z1READER = csv.reader(csvfile, delimiter=' ', quotechar='|')
    for row in r1z1READER:
        LIST_X.append(float(row[0]))






LIST_X.sort()
n = len(LIST_X)
NUM_X = [i for i in range(1,n+1)]

MIN_X = LIST_X[0]
MAX_X = LIST_X[-1]

intervals = n // 10
delta = round((MAX_X - MIN_X)/intervals,2)











RAZMAH = MAX_X - MIN_X
MATH_WAIT = sum(LIST_X)/n
DISPERSION = disp(LIST_X,MATH_WAIT,n)
COEF_ASSYM = CoAs(LIST_X,MATH_WAIT,n,DISPERSION)
MEDIANA = med(LIST_X,n)
INTERQUART_SMTH = quart(LIST_X,n,3,4) - quart(LIST_X,n,1,4)
MODA = moda(LIST_X,n)
KURT = kurt(LIST_X)
STANDAT_SMTH = round(sqrt(DISPERSION),2)




print(f"Вариационный ряд:\n{LIST_X}\n"
      f"Размах: {round(RAZMAH,2)}\n"
      f"Мат ожидание: {round(MATH_WAIT,2)}\n"
      f"Дисперсия: {round(DISPERSION,2)}\n"
      f"Коэф ассиметрии: {round(COEF_ASSYM,2)}\n"
      f"Медиана: {round(MEDIANA,2)}\n"
      f"Интерквартальная широта: {round(INTERQUART_SMTH,2)}\n"
      f"Квартиль 1: {quart(LIST_X,n,1,4)}\n"
      f"Квартиль 3: {quart(LIST_X,n,3,4)}\n"
      f"Минимум: {MIN_X}\n"
      f"Максимум: {MAX_X}\n"
      f"Мода: {MODA}\n"
      f"Эксцесса: {round(KURT,2)}\n"
      f"Стандартное отклонение:{STANDAT_SMTH}\n"
      f"Шаг: {delta}"
      )

VER_X = []

EMP_X = []

for i in range(n):
    EMP_X.append(round((i+1)/n,2))

for _ in range(n):
    for i in range(1,n):
        if LIST_X[i] == LIST_X[i-1]:
            EMP_X[i-1] = EMP_X[i]



for x in LIST_X:
    VER_X.append(0)


d = {}
c = round(MIN_X-round(delta/2,2))
for i in range(n):
    c = round(c,2)
    if LIST_X[i] < c:
        d[c] = d.get(c,0) + 1
        VER_X[i] = d[c]
    else:
        c = round(c + delta,2)
        d[c] = d.get(c,0) + 1
        VER_X[i] = d[c]


print(f"Интервалы:")

tempsmth = round(MIN_X-round(delta/2,2))

while (tempsmth < MAX_X):
    print(round(tempsmth,2)," - ",round(tempsmth + delta,2))
    tempsmth += delta
print(d)

dd = {}


smthfordata = []
smthfordata2 = []
smthfordata.append(1)
smthfordata2.append(LIST_X[0])
for i in range(1,n):
    if LIST_X[i] == LIST_X[i-1]:
        smthfordata.append(smthfordata[i-1])
    else:
        smthfordata.append(smthfordata[i-1]+1)
        smthfordata2.append(LIST_X[i])



#make data:
ddd = [round(y/n,2) for x,y in d.items()]
X = np.arange(len(list(d.keys())))
XX = np.arange(n)
XXX = np.arange(len(smthfordata2))
fig, ax = plt.subplots(nrows=2,ncols=2)



ax[0,0].set_title("Частотная гистограмма")
ax[0,0].bar(X,d.values(),0.99)
ax[0,0].set_xticks(X,d.values())

ax[0,1].set_title("Вероятностная гистограмма")
ax[0,1].bar(X, ddd,0.99)
ax[0,1].set_xticks(X,ddd)

ax[1,0].set_title("Эмпирическая...")
ax[1,0].stairs(EMP_X,linewidth=1)
ax[1,0].set_xticks(XX,LIST_X)
ax[1,0].set_xlim(0,126)

ax[1,1].set_title("Распределение данных")
ax[1,1].plot([i+1 for i in range(n)],smthfordata)
ax[1,1].plot    ([i+1 for i in range(n)],smthfordata,'c*',linewidth=0.1)
ax[1,1].set_yticks(XXX,smthfordata2)
ax[1,1].grid(color='gray',linestyle=':',linewidth=1)

print(EMP_X)
plt.show()
