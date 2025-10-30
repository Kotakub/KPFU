import numpy as np
from PIL import Image
from pylab import *
from lab1 import *
from lab3 import *


def get_accumulated_image(image, theta_res=1):
    Y, X = image.shape

    max_ro = int(np.ceil(np.sqrt(Y**2 + X**2)))
    ros = np.linspace(-max_ro, max_ro, max_ro)

    thetas = np.deg2rad(np.arange(-90, 180, theta_res))
    accumulated_image = np.zeros((len(ros), len(thetas)))
    borders_y, borders_x = np.nonzero(image)

    for i in range(len(borders_x)):
        x = borders_x[i]
        y = borders_y[i]
        for theta_i, theta in enumerate(thetas):
            ro = x * np.cos(theta) + y * np.sin(theta)
            ro_i = np.argmin(np.abs(ros - ro))
            accumulated_image[ro_i, theta_i] += 1

    return accumulated_image, thetas, ros


def find_local_maxima(accumulator):
    threshold = 0.4 * np.max(accumulator)
    maxima = []
    Y, X = accumulator.shape

    for y in range(1, Y - 1):
        for x in range(1, X - 1):
            if accumulator[y, x] > threshold:
                if (
                    accumulator[y, x] >= accumulator[y - 1 : y + 2, x - 1 : x + 2]
                ).all():
                    maxima.append((y, x, accumulator[y, x]))

    return [(ro_idx, theta_idx) for ro_idx, theta_idx, _ in maxima]


def draw_lines_on_image(image, maxima, thetas, ros):
    result = np.copy(image)
    if len(result.shape) == 2:
        result = np.stack([result, result, result], axis=-1)

    Y, X = image.shape[:2]

    colors = [
        [255, 0, 0],
        [0, 255, 0],
        [0, 0, 255],
        [255, 255, 0],
        [255, 0, 255],
        [0, 255, 255],
        [255, 128, 0],
        [128, 0, 255],
        [0, 255, 128],
        [255, 0, 128],
        [128, 255, 0],
        [0, 128, 255],
        [255, 128, 128],
        [128, 255, 128],
        [128, 128, 255],
        [255, 255, 128],
        [255, 128, 255],
        [128, 255, 255],
        [192, 64, 0],
        [64, 192, 0],
        [192, 0, 64],
        [0, 192, 64],
        [64, 0, 192],
        [0, 64, 192],
        [255, 64, 0],
        [255, 0, 64],
        [64, 255, 0],
        [0, 255, 64],
        [64, 0, 255],
        [0, 64, 255],
        [192, 128, 0],
        [192, 0, 128],
        [128, 192, 0],
        [0, 192, 128],
        [128, 0, 192],
        [0, 128, 192],
        [255, 192, 0],
        [255, 0, 192],
        [192, 255, 0],
        [0, 255, 192],
        [192, 0, 255],
        [0, 192, 255],
        [128, 64, 0],
        [128, 0, 64],
        [64, 128, 0],
        [0, 128, 64],
        [64, 0, 128],
        [0, 64, 128],
        [255, 64, 128],
        [255, 128, 64],
        [128, 255, 64],
        [64, 255, 128],
        [128, 64, 255],
        [64, 128, 255],
        [192, 64, 128],
        [192, 128, 64],
        [128, 192, 64],
        [64, 192, 128],
        [128, 64, 192],
        [64, 128, 192],
        [224, 32, 0],
        [224, 0, 32],
        [32, 224, 0],
        [0, 224, 32],
        [32, 0, 224],
        [0, 32, 224],
        [160, 96, 0],
        [160, 0, 96],
        [96, 160, 0],
        [0, 160, 96],
        [96, 0, 160],
        [0, 96, 160],
        [255, 96, 32],
        [255, 32, 96],
        [96, 255, 32],
        [32, 255, 96],
        [96, 32, 255],
        [32, 96, 255],
        [192, 96, 32],
        [192, 32, 96],
        [96, 192, 32],
        [32, 192, 96],
        [96, 32, 192],
        [32, 96, 192],
        [224, 160, 0],
        [224, 0, 160],
        [160, 224, 0],
        [0, 224, 160],
        [160, 0, 224],
        [0, 160, 224],
        [255, 160, 96],
        [255, 96, 160],
        [160, 255, 96],
        [96, 255, 160],
        [160, 96, 255],
        [96, 160, 255],
    ]

    for i, (ro_i, theta_i) in enumerate(maxima):
        color = colors[i % len(colors)]
        ro = ros[ro_i]
        theta = thetas[theta_i]

        # Вычисляем точки пересечения с границами изображения
        points = []

        # Левая граница (x = 0)
        y_left = (
            (ro - 0 * np.cos(theta)) / np.sin(theta) if np.sin(theta) != 0 else None
        )
        if y_left is not None and 0 <= y_left < Y:
            points.append((0, int(y_left)))

        # Правая граница (x = X-1)
        y_right = (
            (ro - (X - 1) * np.cos(theta)) / np.sin(theta)
            if np.sin(theta) != 0
            else None
        )
        if y_right is not None and 0 <= y_right < Y:
            points.append((X - 1, int(y_right)))

        # Верхняя граница (y = 0)
        x_top = (ro - 0 * np.sin(theta)) / np.cos(theta) if np.cos(theta) != 0 else None
        if x_top is not None and 0 <= x_top < X:
            points.append((int(x_top), 0))

        # Нижняя граница (y = Y-1)
        x_bottom = (
            (ro - (Y - 1) * np.sin(theta)) / np.cos(theta)
            if np.cos(theta) != 0
            else None
        )
        if x_bottom is not None and 0 <= x_bottom < X:
            points.append((int(x_bottom), Y - 1))

        # Убираем дубликаты и оставляем только 2 уникальные точки
        points = list(set(points))
        if len(points) >= 2:
            line_points = bresenham(points[0], points[1])
            for x, y in line_points:
                if 0 <= x < X and 0 <= y < Y:
                    result[y, x] = color

    return result


def bresenham(point1, point2):
    x0 = int(np.floor(point1[0]))
    y0 = int(np.floor(point1[1]))
    x1 = int(np.floor(point2[0]))
    y1 = int(np.floor(point2[1]))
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


if __name__ == "__main__":
    original_image = np.array(Image.open("4 GRADE/Files/Аудитория.jpg"))
    bordered_image, direct = algorithm_Kenny(image=original_image)
    accumulated_image, thetas, ros = get_accumulated_image(bordered_image, theta_res=1)
    blurred_image = get_blurred_image(image=accumulated_image, filterSize=3)

    # Находим максимумы правильно
    maxima = find_local_maxima(blurred_image)

    lined_image = draw_lines_on_image(
        image=original_image, maxima=maxima, thetas=thetas, ros=ros
    )

    plt.figure(figsize=(16, 12))

    # 1. Исходное изображение
    plt.subplot(2, 3, 1)
    plt.imshow(original_image)
    plt.title("Исходное изображение")
    plt.axis("off")

    # 2. Бинарное с границами (Кэнни)
    plt.subplot(2, 3, 2)
    plt.imshow(bordered_image, cmap="gray")
    plt.title("Бинарное изображение с границами")
    plt.axis("off")

    # 3. Заполненный кумулятивный массив
    plt.subplot(2, 3, 3)
    plt.imshow(accumulated_image)
    plt.title("Заполненный кумулятивный массив")

    # 5. Найденные прямые на исходном изображении
    plt.subplot(2, 3, 5)
    plt.imshow(lined_image)
    plt.title("Найденные прямые на исходном изображении")
    plt.axis("off")

    # 6. Найденные прямые на бинарном изображении
    plt.subplot(2, 3, 6)
    bordered_with_lines = draw_lines_on_image(bordered_image, maxima, thetas, ros)
    plt.imshow(bordered_with_lines)
    plt.title("Найденные прямые на бинарном изображении")
    plt.axis("off")

    plt.tight_layout()
    plt.show()
