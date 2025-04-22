import random
from random import *
import numpy as np
import math

def PrintTable(table):
    for row in table:
        print(" ".join(f"{elem:3}" for elem in row))

def TextIntoStat(text):
    text = text.replace(' ','').replace('\n','')
    Ht = 0
    Ha = 0
    symbols = {}
    lenthh = 0
    for s in text:
        lenthh += 1
        if s not in symbols:
            symbols[s] = [0,0,0]
        symbols[s][0] += 1

        if lenthh == 1000:
            for key in symbols.keys():
                symbols[key][1] = symbols[key][0]/1000
                Ht -= symbols[key][1]*math.log(symbols[key][1],2)
    for key in symbols.keys():
        symbols[key][2] = symbols[key][0]/lenthh
        Ha -= symbols[key][2]*math.log(symbols[key][2],2)
        print(Ht,Ha)
    return symbols, lenthh, Ht, Ha

def PhotoIntoStat(pixels):
    
    Ht = 0
    Ha = 0
    pixels_dict = {}
    lenthh = 0
    for pixel in pixels:
        lenthh += 1
        pix = f'({pixel[0]},{pixel[1]},{pixel[2]})'
        if pix not in pixels_dict:
            pixels_dict[pix] = [0,0,0]
        pixels_dict[pix][0] += 1

    for key in pixels_dict.keys():
        pixels_dict[key][2] = pixels_dict[key][0]/lenthh
        Ha -= pixels_dict[key][2]*math.log(pixels_dict[key][2],2)
        print(Ht,Ha)
    return pixels_dict, lenthh, Ha
