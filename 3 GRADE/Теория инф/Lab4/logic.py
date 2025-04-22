import random
from random import *
import numpy as np
import heapq
import json
import tkinter as tk


def PrintTable(table):
    for row in table:
        print(" ".join(f"{elem:3}" for elem in row))


def LZW(text, filename, text_widget):
    dictionary = {chr(i): i for i in range(1920)}
    current_string = ""
    codes = []
    code_index = 1920

    for symbol in text:
        current_string_with_symbol = current_string + symbol
        if current_string_with_symbol in dictionary:
            current_string = current_string_with_symbol
        else:
            if current_string:
                codes.append(dictionary[current_string])
            dictionary[current_string_with_symbol] = code_index
            code_index += 1
            current_string = symbol

    if current_string:
        codes.append(dictionary[current_string])

    with open(f"{filename.replace('.txt','')} LZW.json", "w+") as json_file:
        json.dump(codes, json_file)
    with open(f"{filename.replace('.txt','')} LZW 2.json", "w+") as json_file:
        json.dump(dictionary, json_file)

    print(codes)

    with open(f"{filename.replace('.txt','')} LZW.txt", "w+") as file:
        for code in codes:
            c = str(code)
            file.write(c)
            text_widget.insert(tk.END, c)
            text_widget.update()
        file.close()


def LZW_decode(codes, text_widget):
    # Инициализация словаря
    dictionary = {i: chr(i) for i in range(1920)}
    current_code = codes[0]
    current_string = dictionary[current_code]
    decoded_string = current_string
    code_index = 1920

    for code in codes[1:]:
        if code in dictionary:
            entry = dictionary[code]
        elif code == code_index:
            entry = current_string + current_string[0]
        else:
            raise ValueError("Invalid LZW code")

        text_widget.insert(tk.END, entry)
        text_widget.update()
        text_widget.after(200)

        dictionary[code_index] = current_string + entry[0]
        code_index += 1
        current_string = entry

    return decoded_string


print(ord("\n"))
