import numpy as np
import random
import time

from PIL import Image
from pylab import *
from lab1 import get_bicolor_image


def delete_noise_salt_pepper(image: Image, filter_size: int = 3):
    if filter_size % 2 == 0:
        filter_size += 1

    pad = filter_size // 2
    padded = np.pad(image, pad, mode="edge")
    fresh_image = np.zeros_like(image)

    Y, X = image.shape
    for y in range(Y):
        for x in range(X):
            frame = padded[y : y + filter_size, x : x + filter_size]
            if sum(frame) == 255 * 8 and frame[1][1] == 0:
                fresh_image[y, x] = 255
            elif sum(frame) == 255 and frame[1][1] == 255:
                fresh_image[y, x] = 0

    return fresh_image


def otsu_func(image: Image):
    hist, bins = np.histogram(image, 256, [0, 256])
    hist = hist.astype(float) / hist.sum()

    best_t = 0
    min_variance = float("inf")

    for t in range(1, 255):
        q1 = np.sum(hist[:t])
        q2 = np.sum(hist[t:])

        if q1 == 0 or q2 == 0:
            continue

        mu1 = np.sum(np.arange(t) * hist[:t]) / q1
        mu2 = np.sum(np.arange(t, 256) * hist[t:]) / q2

        sigma1 = np.sum(((np.arange(t) - mu1) ** 2) * hist[:t]) / q1
        sigma2 = np.sum(((np.arange(t, 256) - mu2) ** 2) * hist[t:]) / q2

        sigma_w = q1 * sigma1 + q2 * sigma2

        if sigma_w < min_variance:
            min_variance = sigma_w
            best_t = t

    binary = np.zeros_like(image)
    binary[image > best_t] = 255

    return binary


def color_segments(image: Image):

    colored = np.zeros((image.shape[0], image.shape[1], 3), dtype=np.uint8)
    unique_segments = np.unique(image)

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

    for i, segment_id in enumerate(unique_segments):
        if segment_id == 0:
            colored[image == segment_id] = [0, 0, 0]
        else:
            color = colors[i % len(colors)]
            colored[image == segment_id] = color

    return colored


def segment_image(image: Image):
    Y, X = image.shape
    visited = np.zeros_like(image, dtype=bool)
    segmented = np.zeros_like(image)

    directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

    current_segment_id = 1

    for y in range(Y):
        for x in range(X):
            if not visited[y, x]:
                if image[y, x] == 255:
                    col = 255
                else:
                    col = 0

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
                            and image[ny, nx] == col
                        ):
                            stack.append((nx, ny))
                for reg_x, reg_y in current_region:
                    segmented[reg_y, reg_x] = current_segment_id
                current_segment_id += 1

    return segmented


def segment_image_histogram(image):

    hist, bins = np.histogram(image, 256, [0, 256])
    minima_indices = find_local_min(hist)
    borders = sorted(minima_indices)
    borders = [0] + borders + [255]

    segmented = np.zeros_like(image)
    visited = np.zeros_like(image, dtype=bool)

    directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    current_segment_id = 1

    Y, X = image.shape
    for y in range(Y):
        for x in range(X):
            if not visited[y, x]:
                pixel_value = image[y, x]
                current_range = None
                for i in range(len(borders) - 1):
                    if borders[i] <= pixel_value < borders[i + 1]:
                        current_range = (borders[i], borders[i + 1])
                        break

                if current_range is None:
                    current_range = (borders[-2], borders[-1])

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

                        if 0 <= nx < X and 0 <= ny < Y and not visited[ny, nx]:
                            neighbor_value = image[ny, nx]
                            if current_range[0] <= neighbor_value < current_range[1]:
                                stack.append((nx, ny))

                for reg_x, reg_y in current_region:
                    segmented[reg_y, reg_x] = current_segment_id
                current_segment_id += 1
    print("Количество сигментов: ", current_segment_id)
    return segmented


def find_local_min(hist):
    minima = []

    for i in range(1, len(hist) - 1):
        if hist[i] < hist[i - 1] and hist[i] < hist[i + 1]:
            minima.append(i)

    return minima


if __name__ == "__main__":
    # Замер общего времени выполнения
    print("=== ВРЕМЯ ВЫПОЛНЕНИЯ ===")
    total_start_time = time.time()

    original_image = np.array(Image.open("4 GRADE/Files/Аудитория.jpg"))

    # 1. Полутоновое изображение
    start_time = time.time()
    bicolor_image = get_bicolor_image(image=original_image)
    bicolor_time = time.time() - start_time
    print(f"Полутоновое преобразование: {bicolor_time:.3f} сек")

    # 2. Метод Оцу
    start_time = time.time()
    binary_image = otsu_func(image=bicolor_image)
    otsu_time = time.time() - start_time
    print(f"Метод Оцу: {otsu_time:.3f} сек")

    # 3. Удаление шума
    start_time = time.time()
    unnoised_image = delete_noise_salt_pepper(image=binary_image)
    denoise_time = time.time() - start_time
    print(f"Удаление шума: {denoise_time:.3f} сек")

    # 4. Сегментация
    start_time = time.time()
    segmented_image = segment_image(image=unnoised_image)
    segmentation_time = time.time() - start_time
    print(f"Сегментация: {segmentation_time:.3f} сек")

    # 5. Раскраска сегментов
    start_time = time.time()
    colored_segmented_image = color_segments(image=segmented_image)
    coloring_time = time.time() - start_time
    print(f"Раскраска сегментов: {coloring_time:.3f} сек")

    # 6. Гистограммная сегментация
    start_time = time.time()
    histogram_segmented = segment_image_histogram(image=bicolor_image)
    hist_segmentation_time = time.time() - start_time
    print(f"Гистограммная сегментация: {hist_segmentation_time:.3f} сек")

    # 7. Раскраска гистограммных сегментов
    start_time = time.time()
    colored_histogram_segmented = color_segments(image=histogram_segmented)
    hist_coloring_time = time.time() - start_time
    print(f"Раскраска гистограммных сегментов: {hist_coloring_time:.3f} сек")

    total_time = time.time() - total_start_time
    print(f"ОБЩЕЕ ВРЕМЯ: {total_time:.3f} сек")

    # Визуализация результатов
    plt.figure(figsize=(18, 12))

    plt.subplot(3, 4, 1)
    plt.imshow(original_image)
    plt.title("Оригинальное изображение")
    plt.axis("off")

    plt.subplot(3, 4, 2)
    plt.imshow(bicolor_image, cmap="gray")
    plt.title("Полутоновое изображение")
    plt.axis("off")

    plt.subplot(3, 4, 3)
    plt.imshow(binary_image, cmap="gray")
    plt.title("После метода Оцу")
    plt.axis("off")

    plt.subplot(3, 4, 4)
    plt.imshow(unnoised_image, cmap="gray")
    plt.title("После удаления шума")
    plt.axis("off")

    plt.subplot(3, 4, 5)
    plt.imshow(segmented_image, cmap="nipy_spectral")
    plt.title("Сегментированное изображение")
    plt.axis("off")

    plt.subplot(3, 4, 6)
    plt.imshow(colored_segmented_image)
    plt.title("Раскрашенные сегменты")
    plt.axis("off")

    plt.subplot(3, 4, 7)
    plt.imshow(histogram_segmented, cmap="nipy_spectral")
    plt.title("Гистограммная сегментация")
    plt.axis("off")

    plt.subplot(3, 4, 8)
    plt.imshow(colored_histogram_segmented)
    plt.title("Раскрашенные сегменты")
    plt.axis("off")

    plt.tight_layout()
    plt.show()
