import tkinter as tk
from tkinter import ttk
from tkinter import *
from tkinter import filedialog
from logic import *

import numpy as np


def TextBtn(window):
    btnText = ttk.Button(window, text="Закодировать текст", command=lambda: OpenText())
    btnText.pack()


def OpenText():
    window = Toplevel()
    window.title("Текст")

    file_path = filedialog.askopenfilename()
    text_widget = tk.Text(window, wrap="word")
    text_widget.pack(expand=True, fill="both")
    if file_path:
        with open(file_path, "r", encoding="utf-8") as file:
            text = (
                file.read()
                # .replace("\n", "")
                .replace("—", "-")
                .replace("…", "...")
                .replace("„", ",,")
                .replace("“", '"')
            )
            text_widget.delete(1.0, tk.END)  # Очистка виджета перед вставкой

            LZW(text, file.name, text_widget)


def BackBtn(window):
    btnBack = ttk.Button(window, text="Декодировать текст", command=lambda: TextBack())
    btnBack.pack()


def TextBack():
    window = Toplevel()
    window.title("Текст")

    file_path = filedialog.askopenfilename()
    text_widget = tk.Text(window, wrap="word")
    text_widget.pack(expand=True, fill="both")
    if file_path:
        with open(file_path, "r", encoding="utf-8") as file:
            text = file.read().replace("\n", "")
            text_widget.delete(1.0, tk.END)  # Очистка виджета перед вставкой

            with open(f"{file.name.replace('.txt','')}.json", "r") as json_file:
                codes = json.load(json_file)
            LZW_decode(codes, text_widget)


def StartApp(window):
    window.configure(background="#7CFC00")
    window.title("Lab3")
    window.mainloop()
