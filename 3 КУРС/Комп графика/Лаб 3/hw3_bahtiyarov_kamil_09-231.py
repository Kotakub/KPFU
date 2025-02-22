import numpy as np
import matplotlib.pyplot as plt
from matplotlib.image import imsave
import random
import math
import matplotlib.animation as animation
from matplotlib.animation import PillowWriter

frames = []
fig = plt.figure()


def draw_circle_old(img, Cx, Cy, radius, weights, color, needShadow=True):

    control_points1 = np.array(
        [  # 3
            [Cx, Cy - radius],
            [Cx, Cy],
            [Cx + radius, Cy],
            [Cx + radius, Cy - radius],
        ]
    )

    control_points2 = np.array(
        [  # 2
            [Cx, Cy + radius],
            [Cx, Cy],
            [Cx - radius, Cy],
            [Cx - radius, Cy - radius],
        ]
    )

    control_points3 = np.array(
        [  # 1
            [Cx, Cy + radius],
            [Cx, Cy],
            [Cx - radius, Cy],
            [Cx - radius, Cy + radius],
        ]
    )

    control_points4 = np.array(
        [  # 4
            [Cx, Cy + radius],
            [Cx, Cy],
            [Cx + radius, Cy],
            [Cx + radius, Cy + radius],
        ]
    )

    control_points_all = [
        control_points1,
        control_points2,
        control_points3,
        control_points4,
    ]
    degree = 5

    circle_points_all = []
    for i in range(4):
        circle_points_all.append(nurbs_circle(control_points_all[i], weights, degree))

    circle_points_all_bresenham = []
    k = 1
    for circle_points in circle_points_all:
        pnts = []
        for i in range(len(circle_points) - 2):
            if k > 2 and radius > 0:
                radius = -radius
            points = bresenham(
                img,
                circle_points[i][0],
                circle_points[i][1] + radius,
                circle_points[i + 1][0],
                circle_points[i + 1][1] + radius,
                color,
            )

            for point in points:
                pnts.append(point)
                set_color(img, point[0], point[1], color)
        k += 1
        circle_points_all_bresenham.append(pnts)

    l = 100000
    for i in circle_points_all_bresenham:
        l = min(len(i), l)

    for i in range(l):
        bresenham(
            img,
            circle_points_all_bresenham[0][i][0],
            circle_points_all_bresenham[0][i][1],
            circle_points_all_bresenham[3][i][0],
            circle_points_all_bresenham[3][i][1],
            color,
            True,
        )
        bresenham(
            img,
            circle_points_all_bresenham[1][i][0],
            circle_points_all_bresenham[1][i][1],
            circle_points_all_bresenham[2][i][0],
            circle_points_all_bresenham[2][i][1],
            color,
            True,
        )

    # Тень
    if needShadow:
        weights_shadow = np.array([1, 1, 1, 4])
        circle_points_shadow = nurbs_circle(control_points4, weights_shadow, degree)
        pnts = []
        for i in range(len(circle_points_shadow) - 2):
            points = bresenham(
                img,
                circle_points_shadow[i][0],
                circle_points_shadow[i][1] + radius,
                circle_points_shadow[i + 1][0],
                circle_points_shadow[i + 1][1] + radius,
                red,
            )
            for point in points:
                pnts.append(point)
                set_color(img, point[0], point[1], red)
        circle_points_all_bresenham.append(pnts)

        l = 100000
        for i in circle_points_all_bresenham:
            l = min(len(i), l)
        for i in range(l):
            bresenham(
                img,
                circle_points_all_bresenham[3][i][0],
                circle_points_all_bresenham[3][i][1],
                circle_points_all_bresenham[4][i][0],
                circle_points_all_bresenham[4][i][1],
                gray,
                True,
            )


def HOC(img, Cx, Cy):
    orange = np.array([255, 165, 0], np.uint8)
    x0 = Cx + 4
    x1 = Cx + 14
    x2 = Cx
    y0 = Cy
    y1 = Cy
    y2 = Cy + 50
    bresenham(img, x0, y0, x1, y1, orange, True)
    points1 = bresenham(img, x1, y1, x2, y2, orange, False)
    points2 = bresenham(img, x0, y0, x2, y2, orange, False)
    for i in range(min(len(points1), len(points2))):
        bresenham(
            img,
            points1[i][0],
            points1[i][1],
            points2[i][0],
            points2[i][1],
            orange,
            True,
        )


def Hat(img, Cx, Cy, radius, weights, color):
    control_points1 = np.array(
        [  # 3
            [Cx, Cy - radius],
            [Cx, Cy],
            [Cx + radius / 2, Cy],
            [Cx + radius / 2, Cy - radius],
        ]
    )

    control_points2 = np.array(
        [  # 2
            [Cx, Cy + radius],
            [Cx, Cy],
            [Cx - radius / 2, Cy],
            [Cx - radius / 2, Cy - radius],
        ]
    )

    control_points3 = np.array(
        [  # 1
            [Cx, Cy + radius],
            [Cx, Cy],
            [Cx - radius / 2, Cy],
            [Cx - radius / 2, Cy + radius],
        ]
    )

    control_points4 = np.array(
        [  # 4
            [Cx, Cy + radius],
            [Cx, Cy],
            [Cx + radius / 2, Cy],
            [Cx + radius / 2, Cy + radius],
        ]
    )

    control_points_all = [
        control_points1,
        control_points2,
        control_points3,
        control_points4,
    ]
    degree = 5
    circle_points_all = []
    for i in range(4):
        circle_points_all.append(nurbs_circle(control_points_all[i], weights, degree))

    circle_points_all_bresenham = []
    k = 1
    for circle_points in circle_points_all:
        pnts = []
        for i in range(len(circle_points) - 2):
            if k > 2 and radius > 0:
                radius = -radius
            points = bresenham(
                img,
                circle_points[i][0],
                circle_points[i][1] + radius,
                circle_points[i + 1][0],
                circle_points[i + 1][1] + radius,
                color,
            )

            for point in points:
                pnts.append(point)
                set_color(img, point[0], point[1], color)
        k += 1
        circle_points_all_bresenham.append(pnts)

    l = 100000
    for i in circle_points_all_bresenham:
        l = min(len(i), l)

    for i in range(l):
        bresenham(
            img,
            circle_points_all_bresenham[0][i][0],
            circle_points_all_bresenham[0][i][1],
            circle_points_all_bresenham[3][i][0],
            circle_points_all_bresenham[3][i][1],
            color,
            True,
        )
        bresenham(
            img,
            circle_points_all_bresenham[1][i][0],
            circle_points_all_bresenham[1][i][1],
            circle_points_all_bresenham[2][i][0],
            circle_points_all_bresenham[2][i][1],
            color,
            True,
        )
    return


def POT(img, Cx, Cy, color):
    control_points = np.array([[Cx + 15, Cy - 25], [Cx + 50, Cy], [Cx + 15, Cy + 25]])
    points = bezier_curve(control_points)
    for point in points:
        set_color(img, point[0], point[1], color)


def bezier_curve(points, num_points=100):
    n = len(points) - 1
    curve = np.zeros((num_points, 2))

    for i in range(num_points):
        t = i / (num_points - 1)
        for k in range(n + 1):
            binom = math.comb(n, k)
            basicPolinomBer = (
                binom * (t**k) * ((1 - t) ** (n - k))
            )  # Базисные полиномы Берштейна
            curve[i] += basicPolinomBer * points[k]

    return curve.astype(int)


def bresenham(img, point1x, point1y, point2x, point2y, color, isDraw=False):
    x0 = int(np.floor(point1x))
    y0 = int(np.floor(point1y))
    x1 = int(np.floor(point2x))
    y1 = int(np.floor(point2y))
    points = []
    deltaX = abs(x1 - x0)
    deltaY = abs(y1 - y0)
    stepX = 1 if x0 < x1 else -1
    stepY = 1 if y0 < y1 else -1
    error = deltaX - deltaY

    while True:
        if not isDraw:
            points.append((x0, y0))
        else:
            set_color(img, x0, y0, color)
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


def create_image(height, width, background_color):
    img = np.zeros((height, width, 4), np.uint8)
    img[:, :, :3] = background_color
    img[:, :, 3] = 255

    return img


def set_color(img, x, y, color):
    yShape, xShape, _ = img.shape
    if x < xShape and y < yShape:
        img[x, y, :3] = color
    return img


def nurbs_circle(control_points, weights, degree, num_points=100):
    n = len(control_points)
    k = degree
    t = np.concatenate(([0] * (k + 1), np.linspace(0, 1, n - k + 2), [1] * (k + 1)))

    u = np.linspace(0, 1, num_points)
    points = np.zeros((num_points, 2))

    for i in range(num_points):

        N = np.zeros(n)
        for j in range(n):
            N[j] = basis_function(j, k, t, u[i])

        chislitel = np.zeros(2)
        delitel = 0.0
        for j in range(n):
            chislitel += N[j] * weights[j] * control_points[j]
            delitel += N[j] * weights[j]

        if delitel > 0:
            points[i] = chislitel / delitel

    return points


# u = np.linspace(0, 1, num_points); t = np.concatenate(([0] * (k + 1), np.linspace(0, 1, n - k + 2), [1] * (k + 1))); k = degree
def basis_function(i, k, t, u):
    if k == 0:
        return np.where((t[i] <= u) & (u < t[i + 1]), 1.0, 0.0)
    else:
        part1 = t[i + k] - t[i]
        term1 = 0.0
        if part1 > 0:
            term1 = (u - t[i]) / part1 * basis_function(i, k - 1, t, u)

        part2 = t[i + k + 1] - t[i + 1]
        term2 = 0.0
        if part2 > 0:
            term2 = (t[i + k + 1] - u) / part2 * basis_function(i + 1, k - 1, t, u)

        return term1 + term2


black = np.array([0, 0, 0], np.uint8)
green = np.array([0, 255, 0], np.uint8)
red = np.array([255, 0, 0], np.uint8)
gray = np.array([128, 128, 128], np.uint8)
white = np.array([255, 255, 255], np.uint8)
burgundy = np.array([128, 0, 32], np.uint8)

height = 600
width = 500

img = create_image(height, width, black)


weights = np.array([1, 1, 1, 1])

Headx = 100
Heady = 250

UpperBodyx = 215
UpperBodyy = 250

LowerBodyx = 380
LowerBodyy = 250

imgFull = create_image(height, width, black)

# Низ
for i in range(100, LowerBodyx):
    tmpImg = imgFull.copy()
    draw_circle_old(tmpImg, i, LowerBodyy, 100, weights, white)  # LowerBody
    im = plt.imshow(tmpImg)
    frames.append([im])
draw_circle_old(imgFull, LowerBodyx, LowerBodyy, 100, weights, white)  # LowerBody
im = plt.imshow(imgFull)
frames.append([im])

# Середина
for i in range(75, UpperBodyx):
    tmpImg = imgFull.copy()
    draw_circle_old(tmpImg, i, UpperBodyy, 75, weights, white)  # UpperBody
    draw_circle_old(
        tmpImg, i - 40, UpperBodyy + 85, 20, weights, white, False
    )  # Hand 1
    draw_circle_old(
        tmpImg, i - 40, UpperBodyy - 85, 20, weights, white, False
    )  # Hand 2
    im = plt.imshow(tmpImg)
    frames.append([im])

draw_circle_old(imgFull, UpperBodyx, UpperBodyy, 75, weights, white)  # UpperBody
draw_circle_old(
    imgFull, UpperBodyx - 40, UpperBodyy + 85, 20, weights, white, False
)  # Hand 1
draw_circle_old(
    imgFull, UpperBodyx - 40, UpperBodyy - 85, 20, weights, white, False
)  # Hand 2
im = plt.imshow(imgFull)
frames.append([im])

# Верх
for i in range(95, Headx):
    tmpImg = imgFull.copy()
    draw_circle_old(tmpImg, i, Heady, 50, weights, white, False)  # Head

    Hat(tmpImg, i - 50, Heady, 45, weights, red)
    Hat(tmpImg, i - 70, Heady, 25, weights, burgundy)

    draw_circle_old(tmpImg, i - 10, Heady - 15, 3, weights, black, False)  # Eye 1
    draw_circle_old(tmpImg, i - 10, Heady + 15, 3, weights, black, False)  # Eye 2

    HOC(tmpImg, i, Heady - 3)  # HOC
    POT(tmpImg, i, Heady, black)  # POT
    im = plt.imshow(tmpImg)
    frames.append([im])

draw_circle_old(imgFull, Headx, Heady, 50, weights, white, False)  # Head

Hat(imgFull, Headx - 50, Heady, 45, weights, red)
Hat(imgFull, Headx - 70, Heady, 25, weights, burgundy)

draw_circle_old(imgFull, Headx - 10, Heady - 15, 3, weights, black, False)  # Eye 1
draw_circle_old(imgFull, Headx - 10, Heady + 15, 3, weights, black, False)  # Eye 2

HOC(imgFull, Headx, Heady - 3)  # HOC
POT(imgFull, Headx, Heady, black)  # POT

for i in range(120):
    im = plt.imshow(imgFull)
    frames.append([im])


ani = animation.ArtistAnimation(fig, frames, interval=1, blit=True, repeat_delay=0)
writer = PillowWriter(fps=24)
ani.save("Snowman.gif", writer=writer)

plt.imshow(imgFull)
plt.show()
