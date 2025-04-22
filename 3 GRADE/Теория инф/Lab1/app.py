import tkinter as tk
from tkinter import ttk
from tkinter import *
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.backends.backend_tkagg as tkagg

from matplotlib.widgets import Slider
import numpy as np


def Table(table):
    
    tableWindow = Toplevel()
    tableWindow.title('Таблица')
    tableWindow.resizable(False,True)

    tree = ttk.Treeview(tableWindow, columns=("Weight", "Height", "Glucose"), show='headings')
    for column in table:
        height = column[0]
        weight = column[1]
        glucose = column[2]
        tree.insert("", tk.END, values=(weight, height,glucose), tags=(f'table{height}{weight}{glucose}',))
    

    tree.heading("Weight", text="Вес")
    tree.heading("Height", text="Рост")
    tree.heading("Glucose", text="Глюкоза")
    # tree.heading("BMI", text="ИМТ")
    
    tree.column("Weight", width=100, anchor='center', stretch=False)
    tree.column("Height", width=100, anchor='center', stretch=False)
    tree.column("Glucose", width=100, anchor='center', stretch=False)
    # tree.column("BMI", width=100, anchor='center', stretch=False)
    tree.config(height=10)

    scrollbar = ttk.Scrollbar(tableWindow, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    


    style = ttk.Style()
    color = 'white'
    style.configure("table", background=color)

    scrollbar.pack(side='left', fill='y')
    tree.pack(side=tk.LEFT, expand=False, fill='both')
    return

def BtnHistogram(listWH, window):
    btnHist = ttk.Button(window, text = 'Показать гистограмму', command=lambda: Histogram(listWH))
    btnHist.pack()
    return

def BtnTable(table,window):
    btnTab = ttk.Button(window, text = 'Показать таблицу', command=lambda: Table(table))
    btnTab.pack()

def BtnGlucose(GlucoseList,window):
    btnGluc = ttk.Button(window, text = 'Показать глюкозу', command=lambda: Glucose(GlucoseList))
    btnGluc.pack()

def StartApp(window):
    window.configure(background='#7CFC00')
    window.title("Lab1")
    window.geometry('1080x720')
    window.mainloop()

def Histogram(listWH):
    HistogramWindow = Toplevel()
    HistogramWindow.title('Гистограмма')

    frame = ttk.Frame(HistogramWindow)
    frame.pack(fill=tk.BOTH, expand=True)
    
    fig, ax = plt.subplots()

    ax.hist(listWH, bins=len(listWH)//10, color='blue', alpha=0.7, edgecolor='black')
    ax.set_title('Гистограмма')
    ax.set_xlabel('Значение')
    ax.set_ylabel('Частота')

    # Отображаем график в Tkinter
    canvas = FigureCanvasTkAgg(fig, master=frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

def Glucose(GlucoseList):
    GlucoseWindow = Toplevel()
    GlucoseWindow.title('Глюкоза')

    # Создаем фигуру и оси для графика
    fig, ax = plt.subplots(figsize=(8, 6))
    canvas = tkagg.FigureCanvasTkAgg(fig, master=GlucoseWindow)
    canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)

    # Создаем слайдер
    slider = tk.Scale(GlucoseWindow, from_=0, to=10, resolution=0.1, orient=tk.HORIZONTAL, command=lambda val: update_plot(float(val), GlucoseList, ax, canvas))
    slider.set(0)
    
    slider.pack(side=tk.BOTTOM, fill=tk.X)

    # Инициализируем график
    update_plot(slider.get(), GlucoseList, ax, canvas)
    
    

def update_plot(t_line, GlucoseList, ax, canvas):
    ax.clear()  # Очищаем оси перед обновлением
    ax.axhline(y=t_line, color='black', linestyle='--')
    x = [i for i in range(len(GlucoseList))]
    colors = ['green' if point < t_line else 'red' for point in GlucoseList]
    ax.scatter(x, GlucoseList, color=colors, s=2)
    
    canvas.draw() 