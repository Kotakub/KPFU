import random
from random import *
import numpy as np

def PrintTable(table):
    for row in table:
        print(" ".join(f"{elem:3}" for elem in row))

def CreateTable(columns):
    table = []
    for _ in range(columns):
        height = randint(165,225)
        weight = randint(62,100)
        bmi = round(weight / ((height / 100) ** 2),2)

        column = [height,weight, 0, bmi]

        table.append(column)
    return table

def MarkTable(table):
    count = 0

    for column in table:
        bmi = column[3]
        if (bmi < 30 and bmi > 17):
            column.append(False)
            count += 1
        else:
            column.append(True)
    print(count)
    
def DeleteMarks(table):
    for column in table:
        if not column[4] :
            table.remove(column)

def ListWeightHeight(table):
    listWH = []
    for column in table:
        if column[4]:

            listWH.append(round(column[1]/column[0],3))
    return sorted(listWH)

def Glucose(table,listWH):
    print(table)
    GlucoseList = []
    std =  np.std(listWH, ddof=1)
    for column in table:
        height = column[0]
        weight = column[1]
        glucose = round((height/weight) + uniform(0,std**2),2)
        column[2] = glucose
        GlucoseList.append(glucose)
    return GlucoseList