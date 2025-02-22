import csv
from math import *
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
def ltb(n,disp,chi):
    return (n*disp)/chi
def chkc(LX,LY,DX,DY,N):
    return (sum([(LX[i] - sum(LX)/N)*(LY[i] - sum(LY)/N)for i in range(N)]) * (1/N))/(np.std(LX)*np.std(LY))

LIST_X = []
LIST_Y = []
with open('r4z2.csv', newline='') as csvfile:
    r3z2READER = csv.reader(csvfile, delimiter=' ', quotechar='|')
    for row in r3z2READER:
        a,b = row[0].split(',')
        LIST_X.append(float(a))
        LIST_Y.append(float(b))





X_N = len(LIST_X)
n = X_N


MATH_WAIT_X = round(sum(LIST_X)/X_N,2)
MATH_WAIT_Y = round(sum(LIST_Y)/X_N,2)

DISPERSIONX = round(disp(LIST_X,MATH_WAIT_X,X_N),2)
DISPERSIONY = round(disp(LIST_Y,MATH_WAIT_Y,X_N),2)

CORRELATION = round(np.corrcoef(LIST_X,LIST_Y)[0,1],2)

CHOSEN_KOEF_COR = round(chkc(LIST_X,LIST_Y,sqrt(DISPERSIONX),sqrt(DISPERSIONY),n),2)

AVG_X = round(sum(LIST_X)/n,2)
AVG_Y = round(sum(LIST_Y)/n,2)

BXY = round(CORRELATION*(np.std(LIST_X)/np.std(LIST_Y)),2)


SEARCHED_X_LIST = [round((AVG_X + BXY * (LIST_Y[i] - AVG_Y)),2) for i in range(n)]
SEARCHED_X = round(AVG_X + (CORRELATION*(sqrt(DISPERSIONX)/sqrt(DISPERSIONY)))*(79-AVG_Y),2)



print(f"{LIST_X}\n"
      f"{LIST_Y}\n"
      f"Объём выборки: {n}\n"
      f"Корреляция: {CORRELATION}\n"
      f"Искомый (х,у): ({SEARCHED_X},79)\n"
      f"Bx/y: {BXY}\n"
      f"Выборочный коэф: {CHOSEN_KOEF_COR}\n"
      f"Мат ожидание: {MATH_WAIT_X}, {MATH_WAIT_Y}\n"
      f"Стандартное отклонение:{sqrt(DISPERSIONX)}, {sqrt(DISPERSIONY)}")


Y_PLOT = []
X_PLOT = []

for x in LIST_X:
    y = AVG_Y + (1/(CORRELATION*(sqrt(DISPERSIONX)/sqrt(DISPERSIONY))))*(x-AVG_X)
    Y_PLOT.append(y)
    X_PLOT.append(x)





fig, ax = plt.subplots()
ax.scatter(LIST_X,LIST_Y,label='Облако точек')
ax.plot(SEARCHED_X_LIST,LIST_Y,label='Линия регрессии',color='green')
ax.scatter(SEARCHED_X,79,label='Оценочная точка',color='red')


ax.legend()

ax.grid(color='gray',linestyle=':',linewidth=1)
plt.savefig('Lab3.png')
plt.show()




