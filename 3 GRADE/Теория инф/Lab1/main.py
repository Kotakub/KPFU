import tkinter as tk
from tkinter import *
from app import *
from logic import *
window = tk.Tk() #Создание самого окна

table = CreateTable(500) #Создание и заполнение таблицы a) + b)

MarkTable(table) #Метка плохих ребят c)

# DeleteMarks(table)

# PrintTable(table) #Вывод таблицы в консоль


listWH = ListWeightHeight(table) #Список соотношений роста и веса, отсортированный

GlucoseList = Glucose(table,listWH)

BtnTable(table,window)

BtnHistogram(listWH, window)

BtnGlucose(GlucoseList, window)

print(GlucoseList)

StartApp(window) #Запустил приложение
