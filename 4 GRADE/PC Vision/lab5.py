import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import math
from lab3 import *
from lab1 import *

BRESENHAM_CIRCLE = [
    (0, 3),
    (1, 3),
    (2, 2),
    (3, 1),
    (3, 0),
    (3, -1),
    (2, -2),
    (1, -3),
    (0, -3),
    (-1, -3),
    (-2, -2),
    (-3, -1),
    (-3, 0),
    (-3, 1),
    (-2, 2),
    (-1, 3),
]


def algorithm_FAST(image: Image, threshold: int = 30):
    Y, X = image.shape[0], image.shape[1]
    keypoints = []

    test_indices = [0, 4, 8, 12]

    for y in range(3, Y - 3):
        for x in range(3, X - 3):
            center_color = image[y, x]

            fast_check = False
            for i in test_indices:
                dx1, dy1 = BRESENHAM_CIRCLE[i]
                dx2, dy2 = BRESENHAM_CIRCLE[(i + 4) % 16]
                dx3, dy3 = BRESENHAM_CIRCLE[(i + 8) % 16]

                col1 = image[y + dy1, x + dx1]
                col2 = image[y + dy2, x + dx2]
                col3 = image[y + dy3, x + dx3]

                if (
                    col1 > center_color + threshold
                    and col2 > center_color + threshold
                    and col3 > center_color + threshold
                ):
                    fast_check = True
                    break

                if (
                    col1 < center_color - threshold
                    and col2 < center_color - threshold
                    and col3 < center_color - threshold
                ):
                    fast_check = True
                    break

            if not fast_check:
                continue

            max_k = 0
            k = 0

            for dx, dy in BRESENHAM_CIRCLE:
                cur_col = image[y + dy, x + dx]
                if cur_col > center_color + threshold:
                    k += 1
                else:
                    k = 0
                max_k = max(max_k, k)

            # Проверяем точки, которые значительно темнее
            k = 0
            for dx, dy in BRESENHAM_CIRCLE:
                cur_col = image[y + dy, x + dx]
                if cur_col < center_color - threshold:
                    k += 1
                else:
                    k = 0
                max_k = max(max_k, k)

            # Если найдена непрерывная последовательность из 12+ точек
            if max_k >= 12:
                keypoints.append((x, y))

    return keypoints


def Harris_detector(
    image: Image, keypoints, R_treshold: int = 10000000, filter_size: int = 5
):

    Gx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
    Gy = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float32)

    Ix = use_Sobel_filter(image=image, sobel_part=Gx)
    Iy = use_Sobel_filter(image=image, sobel_part=Gy)

    gaus_filter = get_filter(size=filter_size)
    filtered_keypoints = []
    for x, y in keypoints:
        if (
            x < filter_size // 2
            or x >= image.shape[1] - filter_size // 2
            or y < filter_size // 2
            or y >= image.shape[0] - filter_size // 2
        ):
            continue

        Ix2 = 0
        Iy2 = 0
        IxIy = 0

        for i in range(-filter_size // 2, filter_size // 2 + 1):
            for j in range(-filter_size // 2, filter_size // 2 + 1):
                w = gaus_filter[i + filter_size // 2, j + filter_size // 2]
                Ix2 += w * Ix[y + j, x + i] ** 2
                Iy2 += w * Iy[y + j, x + i] ** 2
                IxIy += w * Ix[y + j, x + i] * Iy[y + j, x + i]

        det = Ix2 * Iy2 - IxIy**2
        tr = Ix2 + Iy2
        R = det - 0.05 * tr**2

        if R > 0 and R > R_treshold:
            filtered_keypoints.append((x, y, R))
    print(f"{len(filtered_keypoints)=}")
    return filtered_keypoints


def get_orientation(image: np.ndarray, keypoints, patch_size: int = 31):
    oriented_keypoints = []
    Y, X = image.shape
    for x, y in keypoints:

        if (
            y - patch_size // 2 < 0
            or y + patch_size // 2 >= Y
            or x - patch_size // 2 < 0
            or x + patch_size // 2 >= X
        ):
            continue

        m01 = 0.0
        m10 = 0.0

        for i in range(-patch_size // 2, patch_size // 2 + 1):
            for j in range(-patch_size // 2, patch_size // 2 + 1):
                m10 += j * image[y + j, x + i]
                m01 += i * image[y + j, x + i]

        angle = math.atan2(m01, m10)
        oriented_keypoints.append((x, y, angle))

    return oriented_keypoints


def generate_point_pairs(n=256, patch_size=31):
    point_pairs = []

    for i in range(n):
        # Generate point pairs with normal distribution approximation
        x1 = int(np.random.normal(0, patch_size**2 / 25))
        y1 = int(np.random.normal(0, patch_size**2 / 25))
        x2 = int(np.random.normal(0, patch_size**2 / 25))
        y2 = int(np.random.normal(0, patch_size**2 / 25))

        # Clip to patch boundaries
        x1 = max(min(x1, patch_size // 2), -patch_size // 2)
        y1 = max(min(y1, patch_size // 2), -patch_size // 2)
        x2 = max(min(x2, patch_size // 2), -patch_size // 2)
        y2 = max(min(y2, patch_size // 2), -patch_size // 2)

        point_pairs.append(((x1, y1), (x2, y2)))

    return point_pairs


def get_oriented_point_pairs(angle, point_pairs, patch_size=31):

    # Округляем угол до ближайшего из 30 предопределенных
    angle_step = 2 * math.pi / 30
    stepped_angle = round(angle / angle_step) * angle_step

    # Матрица поворота
    cos_a = math.cos(stepped_angle)
    sin_a = math.sin(stepped_angle)

    rotated_pairs = []
    for (x1, y1), (x2, y2) in point_pairs:

        rx1 = x1 * cos_a - y1 * sin_a
        ry1 = x1 * sin_a + y1 * cos_a

        rx2 = x2 * cos_a - y2 * sin_a
        ry2 = x2 * sin_a + y2 * cos_a

        # Округляем и ограничиваем диапазон
        rx1 = int(round(rx1))
        ry1 = int(round(ry1))
        rx2 = int(round(rx2))
        ry2 = int(round(ry2))

        # Ограничиваем размер патча
        rx1 = max(min(rx1, patch_size // 2), -patch_size // 2)
        ry1 = max(min(ry1, patch_size // 2), -patch_size // 2)
        rx2 = max(min(rx2, patch_size // 2), -patch_size // 2)
        ry2 = max(min(ry2, patch_size // 2), -patch_size // 2)

        rotated_pairs.append(((rx1, ry1), (rx2, ry2)))

    return rotated_pairs


def get_descriptor(image: Image, oriented_keypoints, point_pairs, patch_size: int = 31):
    descriptors = []
    valid_keypoints = []

    Y, X = image.shape

    for x, y, angle in oriented_keypoints:
        # Проверяем, чтобы патч не выходил за границы
        if (
            y - patch_size // 2 < 0
            or y + patch_size // 2 >= Y
            or x - patch_size // 2 < 0
            or x + patch_size // 2 >= X
        ):
            continue

        # Получаем повернутые пары точек для данного угла
        rotated_pairs = get_oriented_point_pairs(angle, point_pairs, patch_size)

        # Строим бинарный дескриптор
        descriptor = []
        for i, ((x1, y1), (x2, y2)) in enumerate(rotated_pairs):
            # Получаем интенсивности в точках пары
            intensity1 = image[y + y1, x + x1]
            intensity2 = image[y + y2, x + x2]

            # Сравниваем и устанавливаем соответствующий бит
            if intensity1 < intensity2:
                descriptor.append(1)
            else:
                descriptor.append(0)

        descriptors.append(descriptor)
        valid_keypoints.append((x, y, angle))

    return valid_keypoints, descriptors


if __name__ == "__main__":
    # original_image = np.array(Image.open("4 GRADE/Files/box_in_scene.png"))
    original_image = np.array(Image.open("4 GRADE/Files/box_resized.png"))
    bicolor_image = get_bicolor_image(image=original_image)
    blurred_image = get_blurred_image(image=bicolor_image, filterSize=5)

    keypoints = algorithm_FAST(image=bicolor_image)

    filtered_keypoints = Harris_detector(image=bicolor_image, keypoints=keypoints)
    filtered_keypoints = sorted(filtered_keypoints, key=lambda kp: kp[2], reverse=True)

    N = original_image.shape[0] * original_image.shape[1] // 2
    final_keypoints = [(x, y) for x, y, _ in filtered_keypoints[:N]]
    oriented_keypoints = get_orientation(image=bicolor_image, keypoints=final_keypoints)

    point_pairs = generate_point_pairs()

    valid_keypoints, descriptors = get_descriptor(
        image=blurred_image,
        oriented_keypoints=oriented_keypoints,
        point_pairs=point_pairs,
    )

    plt.figure(figsize=(12, 8))
    plt.imshow(bicolor_image, cmap="gray")

    # Рисуем ключевые точки
    xs = [kp[0] for kp in valid_keypoints]
    ys = [kp[1] for kp in valid_keypoints]

    plt.scatter(xs, ys, c="red", s=20, marker="o", edgecolors="white", linewidths=0.5)
    plt.axis("off")
    plt.tight_layout()
    plt.show()
