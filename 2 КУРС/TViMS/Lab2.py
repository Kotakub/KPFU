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

from scipy.stats import chi2

def disp(X,MW,N):
    tmpS = 0
    for i in X:
        tmpS += (i - MW) ** 2
    return tmpS/N
def ltb(n,disp,chi):
    return (n*disp)/chi

LIST_X = []
with open('r3z2.csv', newline='') as csvfile:
    r3z2READER = csv.reader(csvfile, delimiter=' ', quotechar='|')
    for row in r3z2READER:
        LIST_X.append(float(row[0]))
LIST_X.sort()





X_N = len(LIST_X)
n = X_N


MATH_WAIT = round(sum(LIST_X)/X_N,2)
DISPERSION = round(disp(LIST_X,MATH_WAIT,X_N),2)
CHI_SQUARE = round(chi2.ppf(0.99,n-1),2)
LOWER_TRUST_BORDER = round(ltb(n,DISPERSION,CHI_SQUARE),2)
print(f"{LIST_X}\n"
      f"Объём выборки: {n}\n"
      f"Мат ожидание: {MATH_WAIT}\n"
      f"Дисперсия: {DISPERSION}\n"
      f"Квантиль распределения Хи-квадрат: {CHI_SQUARE}\n"
      f"Нижняя доверительная граница: {LOWER_TRUST_BORDER}")
