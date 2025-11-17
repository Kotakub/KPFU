import numpy as np
from PIL import Image
from pylab import *
from lab1 import *


def algorithm_Kenny(image: Image):
    # 0. Перевести изображение в полутоновое
    bicolor_image = get_bicolor_image(image=image)

    # 1. Размыть изображение
    blurred_image = get_blurred_image(image=bicolor_image, filterSize=9, dispersion=20)

    # 2. Вычислить градиент изображения
    Gx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
    Gy = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float32)

    Ix = use_Sobel_filter(image=blurred_image, sobel_part=Gx)
    Iy = use_Sobel_filter(image=blurred_image, sobel_part=Gy)

    # 3. Вычислить магнитуду и направление градиента
    magnitude = np.sqrt(Ix**2 + Iy**2)
    direction = np.arctan2(Iy, Ix)

    # 4. Округлить направление градиента
    directions = [0, 45, 90, 135, 180, 225, 270, 315]
    for dir in directions:
        Y, X = direction.shape
        for y in range(Y):
            for x in range(X):
                if abs((direction[y][x] * 180 / np.pi) - dir) <= 22.5:
                    direction[y][x] = dir
                    break

    # 5. Применить процедуру подавления немаксимумов вдоль направления градиентов
    killed_image = kill_non_max(image=magnitude, direction=direction)

    # 6. Применить процедуру гистерезиса
    bordered_image = use_hysteresis(killed_image)

    return bordered_image, direction


def use_Sobel_filter(image: Image, sobel_part):
    padded_image = np.pad(array=image, pad_width=1, mode="reflect")
    filtered_image = np.zeros_like(image)

    Y, X = image.shape
    for y in range(Y):
        for x in range(X):
            filtered_image[y, x] = np.sum(
                sobel_part * padded_image[y : y + 3, x : x + 3]
            )

    return filtered_image


def kill_non_max(image: Image, direction: int):
    killed_image = np.zeros_like(image)

    Y, X = image.shape
    for y in range(1, Y - 1):
        for x in range(1, X - 1):
            dir = direction[y][x]
            neighbors = []

            if dir == 0 or dir == 180:
                neighbors = [image[y][x + 1], image[y, x - 1]]
            elif dir == 45 or dir == 225:
                neighbors = [image[y + 1][x + 1], image[y - 1, x - 1]]
            elif dir == 90 or dir == 270:
                neighbors = [image[y + 1][x], image[y - 1, x]]
            elif dir == 135 or dir == 315:
                neighbors = [image[y - 1][x + 1], image[y + 1, x - 1]]
            else:
                neighbors = [0, 0]
            if image[y][x] >= neighbors[0] and image[y][x] >= neighbors[1]:
                killed_image[y][x] = image[y][x]

    return killed_image


def use_hysteresis(image: Image, Thigh: int = 100, Tlow: int = 200):
    bordered_image = np.zeros_like(image, dtype=np.uint8)
    bordered_image[image >= Thigh] = 255

    directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    visited = np.zeros_like(image, dtype=bool)
    Y, X = image.shape
    for y in range(Y):
        for x in range(X):
            if not visited[y, x] and bordered_image[y, x] == 255:
                stack = [(x, y)]
                current_region = []

                while stack:
                    cx, cy = stack.pop()

                    if visited[cy, cx]:
                        continue

                    visited[cy, cx] = True
                    current_region.append((cx, cy))

                    for dx, dy in directions:
                        nx, ny = cx + dx, cy + dy

                        if (
                            0 <= nx < X
                            and 0 <= ny < Y
                            and not visited[ny, nx]
                            and bordered_image[ny, nx] < Thigh
                            and bordered_image[ny, nx] > Tlow
                        ):
                            stack.append((nx, ny))

                for reg_x, reg_y in current_region:
                    bordered_image[reg_y, reg_x] = 255

    return bordered_image


if __name__ == "__main__":
    original_image = np.array(Image.open("4 GRADE/Files/scary_kitty.jpg"))

    # 0. Перевести изображение в полутоновое
    bicolor_image = get_bicolor_image(image=original_image)

    # 1. Размыть изображение
    blurred_image = get_blurred_image(image=bicolor_image, filterSize=9, dispersion=20)

    # 2. Вычислить градиент изображения
    Gx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
    Gy = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float32)

    Ix = use_Sobel_filter(image=blurred_image, sobel_part=Gx)
    Iy = use_Sobel_filter(image=blurred_image, sobel_part=Gy)

    # 3. Вычислить магнитуду и направление градиента
    magnitude = np.sqrt(Ix**2 + Iy**2)
    direction = np.arctan2(Iy, Ix)

    # 4. Округлить направление градиента
    directions = [0, 45, 90, 135, 180, 225, 270, 315]
    for dir in directions:
        Y, X = direction.shape
        for y in range(Y):
            for x in range(X):
                if abs((direction[y][x] * 180 / np.pi) - dir) <= 22.5:
                    direction[y][x] = dir
                    break

    # 5. Применить процедуру подавления немаксимумов вдоль направления градиентов
    killed_image = kill_non_max(image=magnitude, direction=direction)

    # 6. Применить процедуру гистерезиса
    bordered_image = use_hysteresis(killed_image)

    # Отображение результатов как в lab1.py
    plt.figure(figsize=(12, 8))

    # 1. Оригинальное изображение
    plt.subplot(2, 3, 1)
    plt.imshow(original_image)
    plt.title("Оригинальное изображение")
    plt.axis("off")

    # 2. Полутоновое изображение
    plt.subplot(2, 3, 2)
    plt.imshow(bicolor_image, cmap="gray")
    plt.title("Полутоновое изображение")
    plt.axis("off")

    # 3. Размытое изображение
    plt.subplot(2, 3, 3)
    plt.imshow(blurred_image, cmap="gray")
    plt.title("Размытое изображение")
    plt.axis("off")

    # 4. Градиент (магнитуда)
    plt.subplot(2, 3, 4)
    plt.imshow(magnitude, cmap="gray")
    plt.title("Градиент (магнитуда)")
    plt.axis("off")

    # 5. После подавления немаксимумов
    plt.subplot(2, 3, 5)
    plt.imshow(killed_image, cmap="gray")
    plt.title("Подавление немаксимумов")
    plt.axis("off")

    # 6. Финальное изображение (Кенни)
    plt.subplot(2, 3, 6)
    plt.imshow(bordered_image, cmap="gray")
    plt.title("Детектор Кенни")
    plt.axis("off")

    plt.tight_layout()
    plt.show()
