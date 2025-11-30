import numpy as np
from PIL import Image
from pylab import *


def get_inverted_image(image: Image):
    return 255 - np.array(image)


def get_bicolor_image(image: Image):
    Y, X = image.shape[0], image.shape[1]
    bicolor_image = np.zeros((Y, X))
    for y in range(Y):
        for x in range(X):
            bicolor_image[y][x] = np.mean(image[y][x])
    return np.array(bicolor_image)


def get_dispersion(image: Image):
    return np.var(image)


def get_noise(image: Image, sigma: int = None, mean: int = 0):
    if sigma == None or sigma <= 0:
        sigma = sqrt(get_dispersion(image))
    noise = np.random.normal(mean, sigma, image.shape).astype(np.uint8)
    return noise


def get_noised_image(image: Image):
    noise = get_noise(image, 1)
    image = image + noise
    return np.clip(image, 0, 255).astype(np.uint8)


def show_image(image: Image):
    imshow(image)
    gray()
    show()


def get_filter(size: int, dispersion: int = 1):
    filter = np.zeros((size, size))
    center = size // 2
    for y in range(size):
        d_y = y - center
        for x in range(size):
            d_x = x - center
            exp = np.exp(-(d_y**2 + d_x**2) / (2 * dispersion))
            filter[y][x] = exp / (2 * np.pi * dispersion)

    return filter / np.sum(filter)


def get_blurred_image(image: Image, filterSize: int, dispersion: int = None):
    if dispersion == None or dispersion <= 0:
        dispersion = get_dispersion(image)

    if filterSize % 2 == 0:
        filterSize += 1

    filt = get_filter(filterSize, dispersion)
    padded_image = np.pad(image, filterSize // 2, "reflect")
    blurred_image = np.zeros_like(image, dtype=np.float32)

    # print(image.shape[0], image.shape[1])
    Y, X = image.shape[0], image.shape[1]
    for y in range(Y):
        for x in range(X):
            region = padded_image[y : y + filterSize, x : x + filterSize]
            blurred_image[y, x] = np.sum(region * filt)
    return blurred_image


def get_equalized_image(image: Image):
    Y, X = image.shape
    cumulative_Y = np.array([0 for i in range(256)])

    # Создаем кумулятивную гистограмму
    for y in range(Y):
        for x in range(X):
            cumulative_Y[int(image[y][x])] += 1

    for y in range(1, len(cumulative_Y)):
        cumulative_Y[y] += cumulative_Y[y - 1]

    # Эквализируем изображение
    for y in range(Y):
        for x in range(X):
            result = (
                (cumulative_Y[int(image[y][x])] - min(cumulative_Y)) / (X * Y - 1)
            ) * 255
            image[y][x] = result

    return image


def show_cumulative_histogram(image: Image, mplt: plt):
    pixel_Y = np.array([0 for i in range(256)])
    pixel_X = np.array(range(256))
    Y, X = image.shape
    for y in range(Y):
        for x in range(X):
            pixel_Y[int(image[y][x])] += 1

    for y in range(1, len(pixel_Y)):
        pixel_Y[y] += pixel_Y[y - 1]
    mplt.bar(pixel_X, pixel_Y)
    return


def show_histogram(image: Image, mplt: plt):
    pixel_Y = np.array([0 for i in range(256)])
    pixel_X = np.array(range(256))

    Y, X = image.shape
    for y in range(Y):
        for x in range(X):
            pixel_Y[int(image[y][x])] += 1
    mplt.bar(pixel_X, pixel_Y)


if __name__ == "__main__":
    original_image = np.array(Image.open("4 GRADE/Files/ПлачМем.jpg"))

    inverted_image = get_inverted_image(image=original_image)
    bicolor_image = get_bicolor_image(image=original_image)
    noised_image = get_noised_image(image=bicolor_image)
    blurred_image = get_blurred_image(image=bicolor_image, filterSize=9, dispersion=20)
    equalized_image = get_equalized_image(image=bicolor_image)

    plt.figure(figsize=(12, 8))
    # Отображение оригинального изображения
    plt.subplot(3, 3, 1)
    plt.imshow(original_image)
    plt.title("Оригинальное изображение")
    plt.axis("off")

    # 2. Инвертирование
    plt.subplot(3, 3, 2)
    plt.imshow(inverted_image)
    plt.title("Инвертированное изображение")
    plt.axis("off")

    # 3. Полутоновое изображение
    plt.subplot(3, 3, 3)
    plt.imshow(bicolor_image, cmap="gray")
    plt.title("Полутоновое изображение")
    plt.axis("off")

    # 4. Добавление шума
    plt.subplot(3, 3, 4)
    plt.imshow(noised_image, cmap="gray")
    plt.title("Изображение с шумом")
    plt.axis("off")

    # 5. Гистограмма зашумленного изображения
    plt.subplot(3, 3, 7)
    show_histogram(noised_image, plt)
    plt.title("Гистограмма")

    # 6. Гауссово размытие
    plt.subplot(3, 3, 6)
    plt.imshow(blurred_image, cmap="gray")
    plt.title("Размытое изображение")
    plt.axis("off")

    # 7.1. Эквализированное изображение
    plt.subplot(3, 3, 5)
    plt.imshow(equalized_image, cmap="gray")
    plt.title("Эквализированное изображение")
    plt.axis("off")

    # 7.2. Кумулятивная гистограмма
    plt.subplot(3, 3, 8)
    show_cumulative_histogram(noised_image, plt)
    plt.title("Кумулятивная гистограмма")

    # 7.3 Эквализированная гистограмма
    plt.subplot(3, 3, 9)
    show_histogram(equalized_image, plt)
    plt.title("Эквализированная гистограмма")

    plt.tight_layout()
    plt.show()
