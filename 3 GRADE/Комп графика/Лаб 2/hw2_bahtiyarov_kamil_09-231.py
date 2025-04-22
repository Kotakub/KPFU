import math
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.image import imsave


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

    def leng(self, other):
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


class Triangle:
    def __init__(self, point1, point2, point3):
        self.point1 = point1
        self.point2 = point2
        self.point3 = point3
        self.ar = self.area()

    def area(self):
        a = self.point1.leng(self.point2)
        b = self.point2.leng(self.point3)
        c = self.point3.leng(self.point1)
        p = (a + b + c) / 2
        final = 0.0
        final += (p * (p - a) * (p - b) * (p - c)) ** 0.5
        return final

    def __repr__(self):
        return f"Triangle(point1={self.point1}, point2={self.point2}, point3={self.point3})"


def Unpack(height, width):
    with open(
        "/Users/kamil/Desktop/KPFU/3 КУРС/Комп графика/Лаб 2/teapot.obj", "r"
    ) as file:
        f = file.readlines()
        file.close()

    max_y = 0.0
    min_y = 10.1
    max_x = 0.0
    min_x = 10.1
    points_row = []
    points = []
    triangles = []
    i = 0
    while i < len(f) and True:
        if f[i][0] == "v":
            cord = f[i].replace("v", "").split()
            points_row.append(
                Point(
                    x=float(cord[0]),
                    y=float(cord[1]),
                )
            )
            max_y = max(max_y, float(cord[1]))
            min_y = min(min_y, float(cord[1]))
            max_x = max(max_x, float(cord[0]))
            min_x = min(min_x, float(cord[0]))
        else:
            break
        i += 1

    width_model = max_x - min_x
    height_model = max_y - min_y
    scale_x = (width / 2) / width_model
    scale_y = (height / 2) / height_model

    for point in points_row:
        scaled_x, scaled_y = ScaleWithMatrix(point, scale_x, scale_y)
        points.append(Point(scaled_x + 960, scaled_y + 540))

    while i < len(f) and True:
        if f[i][0] == "f":
            dots = f[i].replace("f", "").split()
            triangles.append(
                Triangle(
                    points[int(dots[0]) - 1],
                    points[int(dots[1]) - 1],
                    points[int(dots[2]) - 1],
                )
            )
        i += 1

    return points, triangles


def ScaleWithMatrix(point, scale_x, scale_y):
    scaleMatrix = [[scale_x, 0, 0], [0, scale_y, 0], [0, 0, 1]]
    coordMatrix = [[point.x], [point.y], [1]]
    newCoordMatrix = [[0], [0], [0]]
    for i in range(3):
        for j in range(1):
            for k in range(3):
                newCoordMatrix[i][j] += scaleMatrix[i][k] * coordMatrix[k][j]
    return newCoordMatrix[0][0], newCoordMatrix[1][0]


def bresenham(point1, point2):
    x0 = int(np.floor(point1.x))
    y0 = int(np.floor(point1.y))
    x1 = int(np.floor(point2.x))
    y1 = int(np.floor(point2.y))
    points = []
    deltaX = abs(x1 - x0)
    deltaY = abs(y1 - y0)
    stepX = 1 if x0 < x1 else -1
    stepY = 1 if y0 < y1 else -1
    error = deltaX - deltaY

    while True:
        points.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        error2 = error * 2
        if error2 > -deltaY:
            error -= deltaY
            x0 += stepX
        if error2 < deltaX:
            error += deltaX
            y0 += stepY
    return points


def draw_triangle(image, triangle, color):
    point1 = triangle.point1
    point2 = triangle.point2
    point3 = triangle.point3

    line_points = bresenham(point1, point2)
    for x, y in line_points:
        if 0 <= x < image.shape[1] and 0 <= y < image.shape[0]:
            image[y, x] = color
    line_points = bresenham(point2, point3)
    for x, y in line_points:
        if 0 <= x < image.shape[1] and 0 <= y < image.shape[0]:
            image[y, x] = color
    line_points = bresenham(point3, point1)
    for x, y in line_points:
        if 0 <= x < image.shape[1] and 0 <= y < image.shape[0]:
            image[y, x] = color


def fill_triangle(img, triangle, color):
    point1 = triangle.point1
    point2 = triangle.point2
    point3 = triangle.point3
    min_x = int(np.floor(min(point1.x, point2.x, point3.x)))
    max_x = int(np.floor(max(point1.x, point2.x, point3.x)))
    min_y = int(np.floor(min(point1.y, point2.y, point3.y)))
    max_y = int(np.floor(max(point1.y, point2.y, point3.y)))
    for x in range(min_x, max_x + 1):
        for y in range(min_y, max_y + 1):
            if is_inside(Point(x, y), triangle):
                img[y, x] = color


def is_inside(point, triangle):
    point1 = triangle.point1
    point2 = triangle.point2
    point3 = triangle.point3
    tr1 = Triangle(point, point2, point3)
    tr2 = Triangle(point1, point, point3)
    tr3 = Triangle(point1, point2, point)
    return abs(tr1.ar) + abs(tr2.ar) + abs(tr3.ar) - abs(triangle.ar) < 0.1


def show_image(img):
    img = np.flipud(img)
    plt.figure()
    plt.imshow(img)
    plt.show()


def create_image(height, width, background_color):
    img = np.zeros((height, width, 4), np.uint8)
    img[:, :, :3] = background_color
    img[:, :, 3] = 255
    return img


height = 1080
width = 1920
points, triangles = Unpack(height=height, width=width)

black = np.array([0, 0, 0], np.uint8)
img = create_image(height + 1, width + 1, black)

i = 0
for triangle in triangles:
    i += 1
    red = np.array([255, 0, 0, 255], np.uint8)
    draw_triangle(img, triangle, red)
    if i % 2 == 0:
        fill_triangle(img, triangle, red)
    print(f"{i}/{len(triangles)}")

img[540, 960] = np.array([0, 255, 0, 255], np.uint8)
show_image(img)
