import random
import math
from lesson_2025_03_22_1 import *


def binar(n):
    if n == 0:
        return "0"
    binary = ""
    while n > 0:
        binary = str(n % 2) + binary
        n = n // 2
    return binary


k = 100

for i in range(k, 0, -1):
    if i != 1:
        a = 2 ** (i - 1)
    else:
        a = 0
    b = (2**i) - 1
    rand1 = random.randint(a, b)
    rand2 = random.randint(a, b)
    rand3 = random.getrandbits(i)
    rand4 = random.getrandbits(i)
    gcd1 = math.gcd(rand1, rand2)
    gcd2 = math.gcd(rand3, rand4)
    print(
        f"{i}: {binar(rand1)} : {binar(rand2)} : {binar(gcd1)} | {(rand3)} : {binar(rand4)} : {binar(gcd2)}"
    )
