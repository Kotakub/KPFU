import tkinter as tk
from tkinter import ttk
from tkinter import *
from tkinter import filedialog
from logic import *

import numpy as np

def TextBtn(window):
    btnText = ttk.Button(window, text = 'Выбрать текст', command=lambda: OpenText())
    btnText.pack()

def OpenText():
    window = Toplevel()
    window.title('Текст')


    file_path = filedialog.askopenfilename()
    text_widget = tk.Text(window, wrap='word')
    text_widget.pack(expand=True, fill='both')
    if file_path:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read()#.replace('\n', '')
            symbols = TextCount(text)
            root = huffman_bin_tree(symbols)

            huffman_codes = huffman_zero_one(root)
            
            text_to_huffman(text, huffman_codes, file.name, root)

            text_widget.delete(1.0, tk.END)  # Очистка виджета перед вставкой
            text_widget.insert(tk.END, text)  # Вставка текста в виджет

def BackBtn(window):
    btnBack = ttk.Button(window, text = 'Выбрать текст', command=lambda: TextBack())
    btnBack.pack()

def TextBack():
    window = Toplevel()
    window.title('Текст')

    file_path = filedialog.askopenfilename()
    text_widget = tk.Text(window, wrap='word')
    text_widget.pack(expand=True, fill='both')
    if file_path:
        with open(file_path, 'r', encoding='utf-8') as file:
            text = file.read().replace('\n', '')
            text_widget.delete(1.0, tk.END)  # Очистка виджета перед вставкой

            with open(f'{file.name.replace('.txt','')}.json', "r") as json_file:
                js_file = json.load(json_file)
                root = json_to_tree(js_file)

            huffman_to_text(text, text_widget, root)
            

def StartApp(window):
    window.configure(background='#7CFC00')
    window.title("Lab3")
    window.mainloop()

