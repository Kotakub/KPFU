import numpy as np
import matplotlib.pyplot as plt
from matplotlib.image import imsave
import random


def create_image(height, width, background_color):
    img = np.zeros((height, width, 4), np.uint8)
    img[:, :, :3] = background_color
    img[:, :, 3] = 255

    return img


def set_color(img, x, y, color):
    img[x, y, :3] = color
    return img


def draw_line(img, x0, y0, x1, y1, color):
    # Bresenham algorithm
    steps_num = int(np.max([np.abs(x0 - x1), np.abs(y0 - y1)]))
    sp = np.linspace(0, 1, steps_num + 1)

    x_coords = np.int32(np.round(x0 * sp + x1 * (1 - sp)))
    y_coords = np.int32(np.round(y0 * sp + y1 * (1 - sp)))

    x_ind = (x_coords >= 0) & (x_coords < img.shape[0])
    y_ind = (y_coords >= 0) & (y_coords < img.shape[1])
    ind = x_ind & y_ind

    x_coords = x_coords[ind]
    y_coords = y_coords[ind]

    img = set_color(img, x_coords, y_coords, color)

    return img


def show_image(img):
    img = np.flipud(img)
    plt.figure()
    plt.imshow(img)
    plt.show()


def bezier_curve(points, num_points=100):
    n = len(points) - 1
    curve = np.zeros((num_points, 2))

    for i in range(num_points):
        t = i / (num_points - 1)
        for k in range(n + 1):
            binom = np.math.comb(n, k)
            basicPolinomBer = (
                binom * (t**k) * ((1 - t) ** (n - k))
            )  # Базисные полиномы Берштейна
            curve[i] += basicPolinomBer * points[k]

    return curve.astype(int)


def create_bezier_curve():
    h = 1024
    w = 1024

    black = np.array([0, 0, 0], np.uint8)
    green = np.array([0, 255, 0], np.uint8)
    red = np.array([255, 0, 0], np.uint8)

    img = create_image(h, w, black)

    # Определите контрольные точки
    pt0 = [random.randint(0, 1024), random.randint(0, 1024)]
    pt1 = [random.randint(0, 1024), random.randint(0, 1024)]
    pt2 = [random.randint(0, 1024), random.randint(0, 1024)]
    # pt3 = [random.randint(0,1024), random.randint(0,1024)]
    control_points = np.array([pt0, pt1, pt2])

    # Нарисуйте контрольные точки

    # Построение кривой Безье
    bezier_points = bezier_curve(control_points)

    # Нарисуйте кривую
    print(bezier_points)
    for i in range(len(bezier_points) - 1):
        draw_line(
            img,
            bezier_points[i][0],
            bezier_points[i][1],
            bezier_points[i + 1][0],
            bezier_points[i + 1][1],
            green,
        )

    for point in control_points:
        img[point[0], point[1], 0] = 255

    show_image(img)


if __name__ == "__main__":
    create_bezier_curve()
