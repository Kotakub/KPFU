import dz1
import csv
import math
import statistics
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import math
import numpy as np
import PIL
from PIL import Image, ImageDraw, ImageFont
from math import sqrt
from dz1 import LIST_X



plt.hist(LIST_X, histtype='step', cumulative=True, bins=len(LIST_X))
plt.show()