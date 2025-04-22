import tkinter as tk
from tkinter import ttk
from tkinter import messagebox, simpledialog
import json
import os
import networkx as nx
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from logic import *
from pathlib import Path


class NodeApp:
    def __init__(self, mainWindow):

        # Основа

        self.mainWindow = mainWindow
        self.graphFrame = None
        self.buttonFrame = None
        self.build_main()

        # Узлы
        self.nodeWindow = None
        self.nodeFrame = None
        self.nodes = {}

        # Каналы
        self.channelsWindow = None
        self.channelsFrame = None
        self.entrySpeed = None
        self.entryPrice = None

        # Соединения
        self.connections = []
        self.connectionWindow = None
        self.connectionFrame = None
        self.variable1Connections = None
        self.variable2Connections = None
        self.addConnectionWindow = None

        # Матрица нагрузки
        self.matrix = {}
        self.matrixWindow = None
        self.matrixFrame = None
        self.addFrame = None
        self.variable1Matrix = None
        self.variable2Matrix = None
        self.smthEntry = None

        # Средняя задержка и стоимость
        self.latencyWindow = None
        self.packetEntry = None

        # Мелочи
        self.load_data()  # Загружаем данные
        self.nodes_btn()  # Добавляем кнопку для открытия таблицы узлов
        self.connections_btn()  # Добавляем кнопку для открытия таблицы соединений
        self.matrix_btn()  # Добавляем кнопку для открытия матрицы нагрузки
        self.channel_btn()  # Добавляем кнопку для открытия таблицы каналов
        self.latency_btn()  # Добавляем кнопку для открытия окна с посдсчётом средней задержки

        # Граф
        self.maxx, self.maxy, self.minx, self.miny = (
            self.max_coord()
        )  # Рассчитываем границы графа
        self.G = None
        self.fig = None
        self.ax = None
        self.canvas = None
        self.update_graph()  # Обновляем граф

    # Узлы
    def nodes_btn(self):
        btnNodes = ttk.Button(
            self.buttonFrame, text="Таблица узлов", command=self.nodes_table
        )
        btnNodes.pack()  # Используем pack для кнопки в основном окне

    def nodes_table(self):

        self.nodeWindow = tk.Toplevel()
        self.nodeWindow.title("Таблица узлов")
        self.nodeFrame = tk.Frame(self.nodeWindow)
        self.nodeFrame.pack(padx=10, pady=10)

        # Заголовки столбцов
        headers = ["Наз. Узла", "X", "Y", "Пропускная способность", "Действия"]
        for col_index, header in enumerate(headers):
            label = tk.Label(self.nodeFrame, text=header, font=("bold", 12))
            label.grid(row=0, column=col_index, padx=5, pady=5)

        # Кнопка для добавления новой строки
        add_button = tk.Button(
            self.nodeWindow, text="Добавить узел", command=self.add_new_node
        )
        add_button.pack(pady=10)  # Используем pack для кнопки в новом окне

        # Добавляем строки с данными
        for row_index, row_data in self.nodes.items():
            self.add_row_node(row_data, row_index)  # +1 для учета заголовка

    def add_row_node(self, row_data, row_index):
        # Создаем метки для данных
        for col_index, value in enumerate(row_data):
            label = tk.Label(self.nodeFrame, text=value)
            label.grid(row=row_index, column=col_index, padx=5, pady=5)

        # Создаем кнопки "Изменить" и "Удалить"
        edit_button = tk.Button(
            self.nodeFrame,
            text="Изменить",
            command=lambda: self.table_btn_edit_node(row_index),
        )
        edit_button.grid(row=row_index, column=len(row_data), padx=5, pady=5)

        delete_button = tk.Button(
            self.nodeFrame,
            text="Удалить",
            command=lambda: self.table_btn_delete_node(row_index),
        )
        delete_button.grid(row=row_index, column=len(row_data) + 1, padx=5, pady=5)

    def add_new_node(self):
        # Запрашиваем данные для новой строки
        new_data = []
        for i in range(4):  # Предполагаем, что у нас 4 колонки данных
            if i == 0:
                value = simpledialog.askstring("Input", f"Введите название узла:")
            elif i == 1:
                value = simpledialog.askinteger("Input", f"Введите X:")
            elif i == 2:
                value = simpledialog.askinteger("Input", f"Введите Y:")
            elif i == 3:
                value = simpledialog.askinteger(
                    "Input", f"Введите пропускную способность (Мбит/с):"
                )
            if value is None:
                return
            new_data.append(value)
        # Проверка на существование такого узла
        for row, row_data in self.nodes.items():
            if (row_data[1] == new_data[1] and row_data[2] == new_data[2]) or row_data[
                0
            ] == new_data[0]:
                messagebox.showerror(
                    "Ошибка",
                    f"Такой узел уже существует: {row_data[0]}",
                )
                return

        self.nodes[f"{len(self.nodes) + 1}"] = new_data
        self.matrix[f"{len(self.nodes)}"] = {}
        self.save_data()
        self.add_row_node(new_data, f"{len(self.nodes) + 1}")  # +1 для учета заголовка
        self.update_graph()

    def table_btn_edit_node(self, row_index):
        # Запрашиваем новые данные для редактирования строки
        new_data = []
        for i in range(4):
            current_value = self.nodeFrame.grid_slaves(row=row_index, column=i)[0].cget(
                "text"
            )
            if i == 0:
                value = simpledialog.askstring(
                    "Input",
                    f"Изменить название узла (Сейчас: {current_value}):",
                    initialvalue=current_value,
                )
            elif i == 1:
                value = simpledialog.askinteger(
                    "Input",
                    f"Изменить X (Сейчас: {current_value}):",
                    initialvalue=current_value,
                )
            elif i == 2:
                value = simpledialog.askinteger(
                    "Input",
                    f"Изменить Y (Сейчас: {current_value}):",
                    initialvalue=current_value,
                )
            elif i == 3:
                value = simpledialog.askinteger(
                    "Input",
                    f"Изменить пропускную способность (Сейчас: {current_value}):",
                    initialvalue=current_value,
                )

            if value is None:  # Если пользователь нажал "Отмена"
                return
            new_data.append(value)

        # Проверка существования такого узла
        for row, row_data in self.nodes.items():
            if (
                row_data[1] == new_data[1]
                and row_data[2] == new_data[2]
                and row_index != row
            ):
                messagebox.showerror(
                    "Ошибка",
                    f"Узел с такими координатами уже существует: {row_data[0]}",
                )
                return

        self.nodes[row_index] = new_data
        self.save_data()

        # Обновляем метки в строке
        for i, value in enumerate(new_data):
            self.nodeFrame.grid_slaves(row=row_index, column=i)[0].config(text=value)
        self.update_graph()

    def table_btn_delete_node(self, row_index):
        print(f"Нажата кновка delete с row_index = {row_index}")
        # Проверяем, существует ли строка
        if int(row_index) >= self.nodeFrame.grid_size()[1]:
            messagebox.showerror("Ошибка", "Строка не существует.")
            return

        # Удаляем строку из таблицы
        for i in range(6):  # Учитываем 4 колонки данных и 2 кнопки
            widget = self.nodeFrame.grid_slaves(row=row_index, column=i)
            if widget:  # Проверяем, существует ли виджет
                widget[0].grid_forget()  # Убираем виджет из сетки

        # Сдвигаем строки вниз
        for r in range(int(row_index) + 1, self.nodeFrame.grid_size()[1]):
            for c in range(6):  # 4 колонки данных и 2 кнопки
                widget = self.nodeFrame.grid_slaves(row=r, column=c)
                if widget:  # Проверяем, существует ли виджет
                    widget[0].grid(
                        row=r - 1, column=c
                    )  # Перемещаем вниз на одну строку

        # Удаляем данные из словаря
        del self.nodes[row_index]

        # Удаляем соединения с этим узлом
        to_del = []
        for con in self.connections:
            to_del.append(con)
        for t in to_del:
            self.connections.remove(t)

        # Удаляем из матрицы нагрузки данные с данным узлом
        del self.matrix[row_index]
        for _, val in self.matrix.items():
            if row_index in val.keys:
                del val[row_index]
        # Добавляем узел
        new_data = {}
        for i, (key, value) in enumerate(self.nodes.items()):
            new_data[i + 1] = value  # Переопределяем индексы от 1 до n

        self.nodes = new_data  # Обновляем данные
        self.save_data()  # Сохраняем в файлы
        self.refresh_table_node()  # Обновляем таблицу
        self.update_graph()

    def refresh_table_node(self):
        # Очищаем таблицу
        for widget in self.nodeFrame.grid_slaves():
            widget.grid_forget()

        # Заголовки столбцов
        headers = ["Наз. Узла", "X", "Y", "Пропускная способность", "Действия"]
        for col_index, header in enumerate(headers):
            label = tk.Label(self.nodeFrame, text=header, font=("bold", 12))
            label.grid(row=0, column=col_index, padx=5, pady=5)

        # Добавляем строки с данными
        for row_index, row_data in self.nodes.items():
            self.add_row_node(row_data, row_index)  # +1 для учета заголовка

    # Соединения
    def connections_btn(self):
        btnConnections = ttk.Button(
            self.buttonFrame, text="Таблица соединений", command=self.connections_table
        )
        btnConnections.pack()  # Используем pack для кнопки в основном окне

    def connections_table(self):

        self.connectionWindow = tk.Toplevel()
        self.connectionWindow.title("Таблица соединений")
        self.connectionFrame = tk.Frame(self.connectionWindow)
        self.connectionFrame.pack(padx=10, pady=10)

        # Заголовки столбцов
        headers = ["Назв. Узла", "Назв. Узла", "Действия"]
        for col_index, header in enumerate(headers):
            label = tk.Label(self.connectionFrame, text=header, font=("bold", 12))
            label.grid(row=0, column=col_index, padx=5, pady=5)

        # Кнопка для добавления новой строки
        add_button = tk.Button(
            self.connectionWindow,
            text="Добавить соединение",
            command=self.add_new_connection_window,
        )
        add_button.pack(pady=10)  # Используем pack для кнопки в новом окне

        print(f"connections in table = {self.connections}")
        # Добавляем строки с данными
        for row_index, row_data in enumerate(self.connections):
            self.add_row_connection(row_data, row_index + 1)

    def add_row_connection(self, row_data, row_index):
        # Создаем метки для данных
        label = tk.Label(self.connectionFrame, text=self.nodes[row_data[0][0]][0])
        label.grid(row=row_index, column=0, padx=5, pady=5)

        label = tk.Label(self.connectionFrame, text=self.nodes[row_data[0][1]][0])
        label.grid(row=row_index, column=1, padx=5, pady=5)

        # Создаем кнопку "Удалить"
        delete_button = tk.Button(
            self.connectionFrame,
            text="Удалить",
            command=lambda: self.table_btn_delete_connection(row_index),
        )
        delete_button.grid(row=row_index, column=2, padx=5, pady=5)

    def table_btn_delete_connection(self, row_index):
        print(f"Нажата кновка delete с row_index = {row_index}")
        # Проверяем, существует ли строка
        if int(row_index) >= self.connectionFrame.grid_size()[1]:
            messagebox.showerror("Ошибка", "Строка не существует.")
            return

        # Удаляем строку из таблицы
        for i in range(3):  # Учитываем 2 колонки данных и 1 кнопки
            widget = self.connectionFrame.grid_slaves(row=row_index, column=i)
            if widget:  # Проверяем, существует ли виджет
                widget[0].grid_forget()  # Убираем виджет из сетки

        # Сдвигаем строки вниз
        for r in range(int(row_index) + 1, self.connectionFrame.grid_size()[1]):
            for c in range(3):  # 2 колонки данных и 1 кнопки
                widget = self.connectionFrame.grid_slaves(row=r, column=c)
                if widget:  # Проверяем, существует ли виджет
                    widget[0].grid(
                        row=r - 1, column=c
                    )  # Перемещаем вниз на одну строку

        # Удаляем данные
        self.connections.pop(int(row_index) - 1)

        self.save_data()
        self.refresh_table_connection()  # Обновляем таблицу
        self.update_graph()

    def add_new_connection_window(self):
        self.addConnectionWindow = tk.Toplevel()
        self.addConnectionWindow.title("Добавить соединений")

        # Создаем переменные для хранения выбранного значения
        self.variable1Connections = tk.StringVar()
        self.variable1Connections.set(
            "Выберите значение"
        )  # Устанавливаем значение по умолчанию
        self.variable2Connections = tk.StringVar()
        self.variable2Connections.set(
            "Выберите значение"
        )  # Устанавливаем значение по умолчанию

        # Список значений для выпадающего списка
        options = [f"{key}. {value[0]}" for key, value in self.nodes.items()]

        # Создаем выпадающий список
        option_menu = tk.OptionMenu(
            self.addConnectionWindow, self.variable1Connections, *options
        )
        option_menu.pack(pady=10)
        option_menu = tk.OptionMenu(
            self.addConnectionWindow, self.variable2Connections, *options
        )
        option_menu.pack(pady=10)

        # Кнопка для подтверждения выбора
        button = tk.Button(
            self.addConnectionWindow,
            text="Подтвердить выбор",
            command=self.add_new_connection,
        )
        button.pack(pady=10)

    def add_new_connection(self):

        selected_value1 = self.variable1Connections.get().split(".")
        selected_value2 = self.variable2Connections.get().split(".")

        con = sorted([selected_value1[0], selected_value2[0]])
        if con in self.connections:
            messagebox.showerror(
                "Ошибка",
                f"Такое соединение уже существует",
            )
        elif con[0] == con[1]:
            messagebox.showerror(
                "Ошибка",
                f"Так нельзя",
            )
        else:
            self.connections.append([con, 0, 0, 0, 0])
            self.save_data()
            self.add_row_connection(
                [con, 0, 0, 0, 0], f"{len(self.connections) + 1}"
            )  # +1 для учета заголовка
            self.update_graph()

    def refresh_table_connection(self):
        # Очищаем таблицу
        for widget in self.connectionFrame.grid_slaves():
            widget.grid_forget()

        # Заголовки столбцов
        headers = ["Назв. Узла", "Назв. Узла", "Действия"]
        for col_index, header in enumerate(headers):
            label = tk.Label(self.connectionFrame, text=header, font=("bold", 12))
            label.grid(row=0, column=col_index, padx=5, pady=5)

        # Добавляем строки с данными
        for row_index, row_data in enumerate(self.connections):
            self.add_row_connection(row_data, row_index + 1)

    # Каналы
    def channel_btn(self):
        btnChannels = ttk.Button(
            self.buttonFrame, text="Таблица каналов", command=self.channel_table
        )
        btnChannels.pack()  # Используем pack для кнопки в основном окне

    def channel_table(self):

        self.channelsWindow = tk.Toplevel()
        self.channelsWindow.title("Таблица каналов")
        self.channelsFrame = tk.Frame(self.channelsWindow)
        self.channelsFrame.pack(padx=10, pady=10)

        # Заголовки столбцов
        headers = [
            "Назв. Узла",
            "Назв. Узла",
            "Пропускная способность",
            "Цена",
            "Действия",
        ]
        for col_index, header in enumerate(headers):
            label = tk.Label(self.channelsFrame, text=header, font=("bold", 12))
            label.grid(row=0, column=col_index, padx=5, pady=5)

        # Заполняем таблицу
        for row_index, row_data in enumerate(self.connections):
            self.add_row_channel(row_data, row_index + 1)

    def add_row_channel(self, row_data, row_index):
        # Создаем метки для данных
        label = tk.Label(self.channelsFrame, text=self.nodes[row_data[0][0]][0])
        label.grid(row=row_index, column=0, padx=5, pady=5)

        label = tk.Label(self.channelsFrame, text=self.nodes[row_data[0][1]][0])
        label.grid(row=row_index, column=1, padx=5, pady=5)

        label = tk.Label(self.channelsFrame, text=row_data[1])
        label.grid(row=row_index, column=2, padx=5, pady=5)

        label = tk.Label(self.channelsFrame, text=row_data[2])
        label.grid(row=row_index, column=3, padx=5, pady=5)

        # Создаем кнопку "Изменить"
        change_button = tk.Button(
            self.channelsFrame,
            text="Изменить",
            command=lambda: self.table_btn_change_channel(row_index),
        )
        change_button.grid(row=row_index, column=4, padx=5, pady=5)

    def table_btn_change_channel(self, row_index):
        self.changeChannelWindow = tk.Toplevel()
        self.changeChannelWindow.title("Изменить канал")

        # Поля с текстом
        labelA = tk.Label(
            self.changeChannelWindow,
            text=f'Откуда: {self.channelsFrame.grid_slaves(row=row_index, column=0)[0].cget(
                "text")}',
        )
        labelB = tk.Label(
            self.changeChannelWindow,
            text=f'Куда: {self.channelsFrame.grid_slaves(row=row_index, column=1)[0].cget(
                "text")}',
        )
        labelA.pack()
        labelB.pack()

        label = tk.Label(
            self.changeChannelWindow, text="Введите пропускную способность"
        )
        label.pack()
        # Поле для ввода пропускной способности
        self.entrySpeed = tk.Entry(self.changeChannelWindow)
        self.entrySpeed.insert(
            0, self.channelsFrame.grid_slaves(row=row_index, column=2)[0].cget("text")
        )
        self.entrySpeed.pack()

        label = tk.Label(self.changeChannelWindow, text="Введите стоимость")
        label.pack()
        # Поле для ввода цены
        self.entryPrice = tk.Entry(self.changeChannelWindow)
        self.entryPrice.insert(
            0, self.channelsFrame.grid_slaves(row=row_index, column=3)[0].cget("text")
        )
        self.entryPrice.pack()

        # Кнопка для подтверждения выбора
        button = tk.Button(
            self.changeChannelWindow,
            text="Сохранить",
            command=lambda: self.change_channel(row_index),
        )
        button.pack(pady=10)

    def change_channel(self, row_index):
        price = self.entryPrice.get()
        speed = self.entrySpeed.get()

        # Проверка, чтобы поле не было пустым и сохранение данных
        if speed != "":
            self.connections[int(row_index) - 1][1] = int(speed)
        if price != "":
            self.connections[int(row_index) - 1][2] = int(price)
        self.save_data()
        self.refresh_table_channel()

    def refresh_table_channel(self):
        # Очищаем таблицу
        for widget in self.channelsFrame.grid_slaves():
            widget.grid_forget()

        # Заголовки столбцов
        headers = [
            "Назв. Узла",
            "Назв. Узла",
            "Пропускная способность",
            "Цена",
            "Действия",
        ]
        for col_index, header in enumerate(headers):
            label = tk.Label(self.channelsFrame, text=header, font=("bold", 12))
            label.grid(row=0, column=col_index, padx=5, pady=5)

        for row_index, row_data in enumerate(self.connections):
            self.add_row_channel(row_data, row_index + 1)

    # Матрица нагрузки
    def matrix_btn(self):
        btnMatrix = ttk.Button(
            self.buttonFrame, text="Матрица нагрузки", command=self.matrix_table
        )
        btnMatrix.pack()  # Используем pack для кнопки в основном окне

    def matrix_table(self):

        self.matrixWindow = tk.Toplevel()
        self.matrixWindow.title("Матрица нагрузки")
        self.matrixFrame = tk.Frame(self.matrixWindow)
        self.matrixFrame.pack(padx=10, pady=10, side="left")
        self.addFrame = tk.Frame(self.matrixWindow)
        self.addFrame.pack(padx=10, pady=10, side="right")

        # Заголовки столбцов
        headers = ["Узел"]
        for key, value in self.nodes.items():
            headers.append(
                f"{value[0]}\n{value[3]}  Мбит/c",
            )
        for col_index, header in enumerate(headers):
            label = tk.Label(self.matrixFrame, text=header, font=("bold", 12))
            label.grid(row=0, column=col_index, padx=5, pady=5)

        # Добавляем строки с данными
        for row_index, row_data in self.matrix.items():
            self.add_row_matrix(row_data, row_index)

        # Панель добавления
        self.variable1Matrix = tk.StringVar()
        self.variable1Matrix.set(
            "Выберите значение"
        )  # Устанавливаем значение по умолчанию
        self.variable2Matrix = tk.StringVar()
        self.variable2Matrix.set(
            "Выберите значение"
        )  # Устанавливаем значение по умолчанию

        # Список значений для выпадающего списка
        options = [f"{key}. {value[0]}" for key, value in self.nodes.items()]

        # Создаем выпадающий список
        option_menu = tk.OptionMenu(self.addFrame, self.variable1Matrix, *options)
        option_menu.pack(pady=10)
        option_menu = tk.OptionMenu(self.addFrame, self.variable2Matrix, *options)
        option_menu.pack(pady=10)

        packet_label = tk.Label(self.addFrame, text="Введите размер:")
        packet_label.pack()
        self.smthEntry = tk.Entry(self.addFrame)
        self.smthEntry.pack()
        # Кнопка для подтверждения выбора
        button = tk.Button(
            self.addFrame,
            text="Сохранить",
            command=self.add_new_matrix_elem,
        )
        button.pack()
        button = tk.Button(
            self.addFrame,
            text="Удалить",
            command=self.delete_matrix_elem,
        )
        button.pack()

    def add_row_matrix(self, row_data, row_index):
        # Добавляем строки таблицы
        for key, value in row_data.items():
            label = tk.Label(self.matrixFrame, text=f"П/c {value}")
            label.grid(row=row_index, column=int(key), padx=5, pady=5)
        label = tk.Label(
            self.matrixFrame,
            text=f"{self.nodes[row_index][0]}\n{self.nodes[row_index][3]}  Мбит/c",
        )
        label.grid(row=row_index, column=0, padx=5, pady=5)
        return

    def delete_matrix_elem(self):
        # Удаляем элемент матрицы
        selected1Matrix = self.variable1Matrix.get().split(".")
        selected2Matrix = self.variable2Matrix.get().split(".")
        del self.matrix[selected1Matrix[0]][selected2Matrix[0]]
        del self.matrix[selected2Matrix[0]][selected1Matrix[0]]
        self.save_data()
        self.refresh_table_matrix()

    def add_new_matrix_elem(self):
        # Сохраняем данные в матрице нагрузки
        selected1Matrix = self.variable1Matrix.get().split(".")
        selected2Matrix = self.variable2Matrix.get().split(".")
        entryMatrix = self.smthEntry.get()
        self.matrix[selected1Matrix[0]][selected2Matrix[0]] = entryMatrix
        self.matrix[selected2Matrix[0]][selected1Matrix[0]] = entryMatrix

        self.save_data()
        self.refresh_table_matrix()
        return

    def refresh_table_matrix(self):
        # Очищаем таблицу
        for widget in self.matrixFrame.grid_slaves():
            widget.grid_forget()

        # Заголовки столбцов
        headers = ["Узел"]
        for key, value in self.nodes.items():
            headers.append(
                f"{value[0]}\n{value[3]}  Мбит/c",
            )
        for col_index, header in enumerate(headers):
            label = tk.Label(self.matrixFrame, text=header, font=("bold", 12))
            label.grid(row=0, column=col_index, padx=5, pady=5)

        # Добавляем строки с данными
        for row_index, row_data in self.matrix.items():
            self.add_row_matrix(row_data, row_index)

    # Рассчёт задержки
    def latency_btn(self):
        btnLatency = ttk.Button(
            self.buttonFrame, text="Средняя нагрузка и цена", command=self.latency_table
        )
        btnLatency.pack()  # Используем pack для кнопки в основном окне

    def latency_table(self):

        self.latencyWindow = tk.Toplevel()
        self.latencyWindow.title("Матрица нагрузки")

        label = tk.Label(self.latencyWindow, text="Введите размер пакета")
        label.pack()

        # Поле для ввода пакета
        self.packetEntry = tk.Entry(self.latencyWindow)
        self.packetEntry.pack()

        calcButton = tk.Button(
            self.latencyWindow, text="Посчитать", command=self.calc_latency
        )
        calcButton.pack()

    def calc_latency(self):
        packet = int(self.packetEntry.get())
        # Подсчёт средней нагрузки с помощью алгоритма дейкстры и нахождение цены
        avg, price = calc_all(packet, self.connections, self.matrix)

        label = tk.Label(self.latencyWindow, text=f"Средняя задержка: {avg}")
        label.pack()
        label = tk.Label(self.latencyWindow, text=f"Цена: {price}")
        label.pack()
        return

    # Граф
    def create_image(self):
        # Очищаем граф
        for widget in self.graphFrame.winfo_children():
            widget.destroy()

        # Создаём изображение
        self.maxx, self.maxy, self.minx, self.miny = self.max_coord()
        self.G = nx.Graph()
        self.fig = Figure(figsize=(self.maxx + 5, self.maxy + 5))
        self.ax = self.fig.add_subplot()
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.graphFrame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(expand=True, fill=tk.BOTH)
        self.canvas.mpl_connect("scroll_event", self.zoom)
        return

    def update_graph(self):
        self.create_image()  # Создаем новое изображение
        ax = self.ax
        G = self.G
        canvas = self.canvas
        connections = self.connections.copy()
        G.clear()  # Очищаем граф перед обновлением
        nodes = []
        pos = {}

        for key, value in self.nodes.items():
            nodes.append(key)
            pos[key] = (value[1], value[2])  # Задание начальных координат для узлов

        # Добавляем узлы
        G.add_nodes_from(nodes)
        # Добавляем связи между узлами
        G.add_edges_from([con[0] for con in connections])

        # Очистка осей и перерисовка графа
        ax.clear()
        nx.draw(G, pos, ax=ax, with_labels=False, node_color="lightblue", node_size=20)

        # Подпись узлов сверху
        for node, value in self.nodes.items():
            ax.text(
                value[1],
                value[2] - 0.11,
                f"{value[0]}\n{value[3]} бит/с",
                fontsize=5,
                ha="center",
                va="bottom",
                color="purple",
            )  # Подпись узлов

        # Обновление канваса
        canvas.draw()

    def zoom(self, event):
        ax = self.ax
        canvas = self.canvas

        # Получаем текущие границы осей
        xlim = ax.get_xlim()
        ylim = ax.get_ylim()
        print(xlim)
        print(ylim)
        # Определяем коэффициент масштабирования
        if event.button == "up":  # Прокрутка вверх
            scale_factor = 1
        elif event.button == "down":  # Прокрутка вниз
            scale_factor = -1
        else:
            return  # Игнорируем другие кнопки

        # Обновляем границы осей
        for x in xlim:
            if x + scale_factor < self.maxx:
                return
        ax.set_xlim([x * scale_factor for x in xlim])

        for y in ylim:
            if y + scale_factor < self.maxx:
                return
        ax.set_ylim([y * scale_factor for y in ylim])

        # Обновляем канвас
        canvas.draw()

    def max_coord(self):
        maxx = 0
        maxy = 0
        minx = 0
        miny = 0
        for _, value in self.nodes.items():
            maxx = max(value[1], maxx)
            maxy = max(value[2], maxy)
            minx = min(value[1], minx)
            miny = min(value[2], miny)
        return maxx, maxy, minx, miny

    # Мелочи
    def build_main(self):
        self.mainWindow.title("Компьютерные сети")
        self.buttonFrame = tk.Frame(self.mainWindow)
        self.buttonFrame.pack(side="right")
        self.graphFrame = tk.Frame(self.mainWindow)
        self.graphFrame.pack()

    def load_data(self):
        # Берём данные из json файла
        current_directory = Path(__file__).parent
        if not os.path.exists(current_directory / "Files" / "nodes.json"):
            with open(current_directory / "Files" / "nodes.json", "w") as json_file:
                json.dump({}, json_file, indent=4)
                json_file.close()
        else:
            with open(current_directory / "Files" / "nodes.json", "r") as json_file:
                self.nodes = json.load(json_file)
                json_file.close()

        if not os.path.exists(current_directory / "Files" / "connections.json"):
            with open(
                current_directory / "Files" / "connections.json", "w"
            ) as json_file:
                json.dump([], json_file, indent=4)
                json_file.close()
        else:
            with open(
                current_directory / "Files" / "connections.json", "r"
            ) as json_file:
                self.connections = json.load(json_file)
                json_file.close()

        if not os.path.exists(current_directory / "Files" / "matrix.json"):
            with open(current_directory / "Files" / "matrix.json", "w") as json_file:
                json.dump({}, json_file, indent=4)
                json_file.close()
        else:
            with open(current_directory / "Files" / "matrix.json", "r") as json_file:
                self.matrix = json.load(json_file)
                json_file.close()
        print(
            f"Загрузил данные\nnodes = {self.nodes}\nconnections = {self.connections}"
        )

    def save_data(self):
        print("Сохраняю данные")
        current_directory = Path(__file__).parent

        with open(current_directory / "Files" / "nodes.json", "w+") as json_file:
            json.dump(self.nodes, json_file)
            json_file.close()

        with open(current_directory / "Files" / "connections.json", "w+") as json_file:
            json.dump(self.connections, json_file)
            json_file.close()

        with open(current_directory / "Files" / "matrix.json", "w+") as json_file:
            json.dump(self.matrix, json_file)
            json_file.close()

    def start_app(self):
        self.mainWindow.mainloop()


# if __name__ == "__main__":
#     root = tk.Tk()
#     app = NodeApp(root)
#     app.start_app()
