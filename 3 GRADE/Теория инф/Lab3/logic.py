import random
from random import *
import numpy as np
import heapq
import json
import tkinter as tk

def PrintTable(table):
    for row in table:
        print(" ".join(f"{elem:3}" for elem in row))

class HuffmanBinTree:
    def __init__(self, symbol=None, amount=None):
        self.symbol = symbol
        self.amount = amount
        self.left = None
        self.right = None

    def __lt__(self, other):
        return self.amount < other.amount

def tree_to_json(node):
    if node is None:
        return None
    return {
        "symbol": node.symbol,
        "amount": node.amount,
        "left": tree_to_json(node.left),
        "right": tree_to_json(node.right)
    }

def json_to_tree(json_obj):
    if json_obj is None:
        return None
    
    node = HuffmanBinTree(symbol=json_obj['symbol'], amount=json_obj['amount'])
    node.left = json_to_tree(json_obj.get('left'))
    node.right = json_to_tree(json_obj.get('right'))
    
    return node
def huffman_bin_tree(symbols):
  
    symbolsQueue = [HuffmanBinTree(symbol, amount) for symbol, amount in symbols.items()]
    heapq.heapify(symbolsQueue)

    # Build the Huffman tree
    while len(symbolsQueue) > 1:
        left_child = heapq.heappop(symbolsQueue)
        right_child = heapq.heappop(symbolsQueue)
        merged_node = HuffmanBinTree(amount=left_child.amount + right_child.amount)
        merged_node.left = left_child
        merged_node.right = right_child
        heapq.heappush(symbolsQueue, merged_node)

    return symbolsQueue[0]

def huffman_zero_one(node, code="", huffman_codes={}):
    if node is not None:
        if node.symbol is not None:
            huffman_codes[node.symbol] = code
        huffman_zero_one(node.left, code + "0", huffman_codes)
        huffman_zero_one(node.right, code + "1", huffman_codes)

    return huffman_codes

def text_to_huffman(text, huffman_codes, filename, root):
    
    print(huffman_codes)
    with open(f'{filename.replace('.txt','')} huffman.txt', "w+") as file:
        for s in text:
            file.write(huffman_codes[s])
        file.close()

    with open(f'{filename.replace('.txt','')} huffman.json', "w+") as json_file:
        tree2json = tree_to_json(root)
        json.dump(tree2json, json_file)

def huffman_to_text(text, text_widget, root):

    curr = root
    for d in text:
        if d == '0':
            curr = curr.left
        else:
            curr = curr.right
 
        # reached leaf node
        if curr.left is None and curr.right is None:
            text_widget.insert(tk.END, curr.symbol) # Вставка символа в виджет
            text_widget.update()  # Обновляем виджет
            text_widget.after(200)
            curr = root

def TextCount(text):
    symbols = {}
    for s in text:
        if s not in symbols:
            symbols[s] = 0
        symbols[s] += 1
    return symbols




