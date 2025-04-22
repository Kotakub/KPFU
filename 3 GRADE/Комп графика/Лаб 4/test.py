import numpy as np
import matplotlib.pyplot as plt
from matplotlib.image import imsave
import random
import math
import matplotlib.animation as animation
from matplotlib.animation import PillowWriter

from old import draw_circle_old

frames = []
fig = plt.figure()


def calc_circle(img, Cx, Cy, radius, weights, color):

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

    k = 1
    for circle_points in circle_points_all:
        for i in range(len(circle_points) - 1):
            if k > 2 and radius > 0:
                radius = -radius
            circle_points[i][1] += radius
        k += 1
    return circle_points_all


def calc_shadow(circle_points, light_point):
    x0, y0, z0 = light_point[0], light_point[1], light_point[2]
    for points in circle_points:
        for i in range(len(points)):
            point_matrix = [[points[i][0]], [points[i][1]], [50], [1]]
            shadow_matrix = [
                [z0, 0, 0 - x0, 0],
                [0, z0, 0 - y0, 0],
                [0, 0, 0, 0],
                [0, 0, 0 - 1, z0],
            ]
            shadow_point = [[0], [0], [0], [0]]
            for p in range(len(shadow_matrix)):
                for j in range(len(point_matrix[0])):
                    for k in range(len(point_matrix)):
                        shadow_point[p][j] += shadow_matrix[p][k] * point_matrix[k][j]

            print(shadow_point)
            for i in range(len(shadow_point) - 1):
                shadow_point[i][0] /= shadow_point[3][0]
            points[i] = [shadow_point[0][0], shadow_point[1][0]]

    return circle_points


def draw_circle(img, circle_points_all, color):
    circle_points_all_bresenham = []
    for circle_points in circle_points_all:
        pnts = []
        for i in range(len(circle_points) - 2):
            points = bresenham(
                img,
                circle_points[i][0],
                circle_points[i][1],
                circle_points[i + 1][0],
                circle_points[i + 1][1],
                color,
            )

            for point in points:
                pnts.append(point)
                set_color(img, point[0], point[1], color)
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

    k = 1
    for circle_points in circle_points_all:
        for i in range(len(circle_points) - 1):
            if k > 2 and radius > 0:
                radius = -radius
            circle_points[i][1] += radius
        k += 1
    return circle_points_all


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
    if x < xShape and x > 0 and y > 0 and y < yShape:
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
yellow = np.array([255, 255, 0], np.uint8)

height = 800
width = 800

img = create_image(height, width, black)


weights = np.array([1, 1, 1, 1])


Headx = 100
Heady = 250

UpperBodyx = 215
UpperBodyy = 250

LowerBodyx = 380
LowerBodyy = 250

imgFull = create_image(height, width, black)


step_y = 2
y = 50
for z in range(200, 50, -1):
    tmpImg = imgFull.copy()
    light_point = [y, 50, z]

    # Низ
    points_lower = calc_circle(
        tmpImg, LowerBodyx, LowerBodyy, 100, weights, white
    )  # LowerBody
    points_shadow = calc_shadow(np.copy(points_lower), light_point)
    draw_circle(tmpImg, points_shadow, gray)

    # Середина
    points_upper = calc_circle(
        tmpImg, UpperBodyx, UpperBodyy, 75, weights, white
    )  # UpperBody
    points_shadow = calc_shadow(np.copy(points_upper), light_point)
    draw_circle(tmpImg, points_shadow, gray)

    points_hand1 = calc_circle(
        tmpImg, UpperBodyx - 40, UpperBodyy + 85, 20, weights, white
    )  # Hand 1
    points_shadow = calc_shadow(np.copy(points_hand1), light_point)
    draw_circle(tmpImg, points_shadow, gray)

    points_hand2 = calc_circle(
        tmpImg, UpperBodyx - 40, UpperBodyy - 85, 20, weights, white
    )  # Hand 2
    points_shadow = calc_shadow(np.copy(points_hand2), light_point)
    draw_circle(tmpImg, points_shadow, gray)

    # Верх
    points_head = calc_circle(tmpImg, Headx, Heady, 50, weights, white)  # Head
    points_shadow = calc_shadow(np.copy(points_head), light_point)
    draw_circle(tmpImg, points_shadow, gray)

    points_hat1 = Hat(tmpImg, Headx - 50, Heady, 45, weights, red)
    points_shadow = calc_shadow(np.copy(points_hat1), light_point)
    draw_circle(tmpImg, points_shadow, gray)

    points_hat2 = Hat(tmpImg, Headx - 70, Heady, 25, weights, burgundy)
    points_shadow = calc_shadow(np.copy(points_hat2), light_point)
    draw_circle(tmpImg, points_shadow, gray)

    points_eye1 = calc_circle(
        tmpImg, Headx - 10, Heady - 15, 3, weights, black
    )  # Eye 1
    points_eye2 = calc_circle(
        tmpImg, Headx - 10, Heady + 15, 3, weights, black
    )  # Eye 2

    # draw_circle_old(tmpImg, light_point[1], light_point[0], 5, weights, yellow, False)

    draw_circle(tmpImg, points_lower, white)
    draw_circle(tmpImg, points_upper, white)
    draw_circle(tmpImg, points_hand1, white)
    draw_circle(tmpImg, points_hand2, white)
    draw_circle(tmpImg, points_head, white)
    draw_circle(tmpImg, points_hat1, red)
    draw_circle(tmpImg, points_hat2, burgundy)
    draw_circle(tmpImg, points_eye1, black)
    draw_circle(tmpImg, points_eye2, black)
    POT(tmpImg, Headx, Heady, black)  # POT

    y += step_y
    if y == 100:
        step_y = -2
    if y == 50:
        step_y = 2
    im = plt.imshow(tmpImg)
    frames.append([im])


ani = animation.ArtistAnimation(fig, frames, interval=1, blit=True, repeat_delay=0)
writer = PillowWriter(fps=20)
ani.save("SnowmanLightTest.gif", writer=writer)

plt.imshow(imgFull)
plt.show()
