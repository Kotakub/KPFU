import tkinter as tk
from tkinter import *
from logic import *
from app import *


if __name__ == "__main__":
    window = tk.Tk()
    App = NodeApp(mainWindow=window)
    App.start_app()
