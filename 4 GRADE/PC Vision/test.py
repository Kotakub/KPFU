import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
from math import sqrt

def get_inverted_image(image: Image):
    return 255 - np.array(image)

def get_bicolor_image(image: Image):
    # Конвертируем в массив numpy, если это еще не сделано
    if isinstance(image, Image.Image):
        image = np.array(image)
    
    # Если изображение уже в оттенках серого
    if len(image.shape) == 2:
        return image
    
    # Для цветного изображения
    Y, X, k = image.shape
    bicolor_image = np.zeros((Y,X))
    for y in range(Y):
        for x in range(X):
            bicolor_image[y][x] = np.mean(image[y][x])
    return np.array(bicolor_image)

def get_dispersion(image: np.ndarray):
    return np.var(image)

def get_noise(image: np.ndarray, sigma: float = None, mean: int = 0):
    if sigma is None:
        sigma = sqrt(get_dispersion(image))
    noise = np.random.normal(mean, sigma, image.shape)
    return noise

def get_noised_image(image: np.ndarray):
    noise = get_noise(image, 1)
    image = image + noise
    return np.clip(image, 0, 255).astype(np.uint8)

def show_image(image: np.ndarray):
    plt.imshow(image, cmap='gray')
    plt.show()

def get_filter(size: int, dispersion: float = 1):
    kernel = np.zeros((size, size))
    center = size // 2
    s = 0
    
    for y in range(size):
        for x in range(size):
            dy = y - center
            dx = x - center
            # Формула гауссова ядра
            kernel[y][x] = np.exp(-(dx**2 + dy**2) / (2 * dispersion))
    
    # Нормализация ядра
    return kernel / np.sum(kernel)

def get_blurred_image(image: np.ndarray, filterSize: int, dispersion: float = None):
    if dispersion is None:
        dispersion = get_dispersion(image)
    elif dispersion == 0:
        dispersion = 1
    
    filt = get_filter(filterSize, dispersion)
    pad_size = filterSize // 2
    padded_image = np.pad(image, pad_size, mode='reflect')
    
    Y, X = image.shape
    blurred_image = np.zeros_like(image, dtype=np.float32)
    
    for y in range(Y):
        for x in range(X):
            # Извлекаем область для свертки
            region = padded_image[y:y+filterSize, x:x+filterSize]
            # Применяем фильтр
            blurred_image[y, x] = np.sum(region * filt)
    
    return blurred_image

def show_histogram(image: np.ndarray, mplt: plt):
    pixel_Y = np.zeros(256)
    pixel_X = np.arange(256)
    
    Y, X = image.shape
    for y in range(Y):
        for x in range(X):
            pixel_val = int(image[y][x])
            if 0 <= pixel_val < 256:
                pixel_Y[pixel_val] += 1
    
    mplt.bar(pixel_X, pixel_Y)

if __name__ == "__main__":
    original_image = Image.open('4 GRADE/Files/миньон.jpg')
    
    inverted_image = get_inverted_image(original_image)
    bicolor_image = get_bicolor_image(original_image)
    noised_image = get_noised_image(bicolor_image)
    blurred_image = get_blurred_image(bicolor_image, 3, 1)
    
    # Отображение оригинального изображения
    plt.figure(figsize=(12, 8))
    plt.subplot(2, 3, 1)
    plt.imshow(original_image)
    plt.title('Оригинальное изображение')
    plt.axis('off')
    
    # 2. Инвертирование
    plt.subplot(2, 3, 2)
    plt.imshow(inverted_image)
    plt.title('Инвертированное изображение')
    plt.axis('off')
    
    # 3. Полутоновое изображение
    plt.subplot(2, 3, 3)
    plt.imshow(bicolor_image, cmap='gray')
    plt.title('Полутоновое изображение')
    plt.axis('off')
    
    # 4. Добавление шума
    plt.subplot(2, 3, 4)
    plt.imshow(noised_image, cmap='gray')
    plt.title('Изображение с шумом')
    plt.axis('off')
    
    # 5. Гистограмма зашумленного изображения
    plt.subplot(2, 3, 5)
    show_histogram(noised_image, plt)
    plt.title('Гистограмма зашумленного изображения')
    
    # 6. Гауссово размытие
    plt.subplot(2, 3, 6)
    plt.imshow(blurred_image, cmap='gray')
    plt.title('Размытое изображение')
    plt.axis('off')
    
    plt.tight_layout()
    plt.show()