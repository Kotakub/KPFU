import tkinter as tk
from tkinter import ttk
from tkinter import *
from tkinter import filedialog
from logic import *
from PIL import Image, ImageTk, ImageOps

def StartApp(window):
    window.title("Lab2")
    window.mainloop()

def TableBtn(window, table):
    btnTab = ttk.Button(window, text = 'Показать статистику', command=lambda: Table(table))
    btnTab.pack()

def Table(table):
    
    tableWindow = Toplevel()
    tableWindow.title('Таблица')

    tree = ttk.Treeview(tableWindow, columns=("Символ", "Количество", "Вероятность для 1000", "Вероятность для всего"), show='headings')
    
    
    sorted_table = {key: table[key] for key in sorted(table)}
    for key, value in sorted_table.items():
        Symbol = key
        Count = value[0]
        Pt = value[1]
        Pa = value[2]
        tree.insert("", tk.END, values=(Symbol, Count, Pt, Pa), tags=(f'table{Symbol}{Count}{Pt}{Pa}',))
    

    tree.heading("Символ", text="Символ")
    tree.heading("Количество", text="Количество")
    tree.heading("Вероятность для 1000", text="P() для 1000")
    tree.heading("Вероятность для всего", text="P() для всего")
    
    tree.column("Символ", width=100, anchor='center', stretch=False)
    tree.column("Количество", width=100, anchor='center', stretch=False)
    tree.column("Вероятность для 1000", width=100, anchor='center', stretch=False)
    tree.column("Вероятность для всего", anchor='center', stretch=False)
    
    tree.config(height=10)

    scrollbar = ttk.Scrollbar(tableWindow, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)

    style = ttk.Style()
    color = 'white'
    style.configure("table", background=color)

    scrollbar.pack(side='left', fill='y')
    tree.pack(side=tk.LEFT, expand=False, fill='both')
    return

def TextBtn(window):
    btnTab = ttk.Button(window, text = 'Выбрать текст', command=lambda: OpenText())
    btnTab.pack()

def OpenText():
    window = Toplevel()
    window.title('Текст')


    file_path = filedialog.askopenfilename()
    text_widget = tk.Text(window, wrap='word')
    text_widget.pack(expand=True, fill='both')
    if file_path:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()
            table, lenthh, Ht, Ha = TextIntoStat(text.lower())

            text_box1 = tk.Text(window, height=10)
            text_box1.pack()
            text_box2 = tk.Text(window, height=10)
            text_box2.pack()
            text_box3 = tk.Text(window, height=10)
            text_box3.pack()

            text_box1.insert(tk.END, f"Количество символов: {lenthh}")
            text_box2.insert(tk.END, f"H для 1000 символов: {Ht*1000}")
            text_box3.insert(tk.END, f"H для всего текста: {Ha*lenthh}")

            


            text_widget.delete(1.0, tk.END)  # Очистка виджета перед вставкой
            text_widget.insert(tk.END, text)  # Вставка текста в виджет
    TableBtn(window=window, table=table)

def PhotoBtn(window):
    btnPhoto = ttk.Button(window, text = 'Выбрать фото', command=lambda: OpenPhoto())
    btnPhoto.pack()

def OpenPhoto():
    window = Toplevel()
    window.title('Фото')
    label = tk.Label(window)
    label.pack(pady=10)
    file_path = filedialog.askopenfilename()
    if file_path:
        # Открываем изображение
        img = Image.open(file_path)
        
        pixels = list(img.getdata())
        table, lenthh, Ha = PhotoIntoStat(pixels)
        
        img = img.resize((300, 300))
        img_tk = ImageTk.PhotoImage(img)
        label.config(image=img_tk)
        label.image = img_tk

        text_box1 = tk.Text(window, height=10)
        text_box1.pack()
        text_box2 = tk.Text(window, height=10)
        text_box2.pack()

        TableBtn(window=window, table=table)
        text_box1.insert(tk.END, f"Количество пикселей: {lenthh}")
        text_box2.insert(tk.END, f"H для всего фото: {Ha*lenthh}")
    
        