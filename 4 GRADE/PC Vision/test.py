import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import math
from lab1 import *
from lab3 import *
from lab5 import *
from lab6 import *


def estimate_affine_transform(src_points, dst_points):
    """
    Оценка аффинного преобразования по точкам соответствия
    """
    if len(src_points) < 3:
        return None

    A = []
    b = []

    for (x1, y1), (x2, y2) in zip(src_points, dst_points):
        A.append([x1, y1, 1, 0, 0, 0])
        A.append([0, 0, 0, x1, y1, 1])
        b.extend([x2, y2])

    A = np.array(A)
    b = np.array(b)

    try:
        # Решаем СЛАУ методом наименьших квадратов
        params = np.linalg.lstsq(A, b, rcond=None)[0]
        M = params.reshape(2, 3)
        return M
    except:
        return None


def apply_affine_transform(points, M):
    points_homogeneous = np.column_stack([points, np.ones(len(points))])
    transformed = M @ points_homogeneous.T
    return transformed.T


def calculate_reprojection_error(src_points, dst_points, transform):
    if transform is None:
        return float("inf")

    transformed_points = apply_affine_transform(src_points, transform)
    errors = np.linalg.norm(transformed_points - dst_points, axis=1)
    return errors


def RANSAC(
    keypoints1, keypoints2, matches, threshold=5.0, max_iterations=1000, confidence=0.99
):

    src_points = []
    dst_points = []

    for match in matches:
        kp1_idx = match["i"]
        kp2_idx = match["best_j"]

        if kp1_idx < len(keypoints1) and kp2_idx < len(keypoints2):
            x1, y1 = keypoints1[kp1_idx]["coords"]
            x2, y2 = keypoints2[kp2_idx]["coords"]
            src_points.append([x1, y1])
            dst_points.append([x2, y2])

    src_points = np.array(src_points)
    dst_points = np.array(dst_points)

    if len(src_points) < 3:
        return None, []

    min_points = 3

    best_inliers = []
    best_transform = None

    iterations = 0
    while iterations < max_iterations:
        # 1. Случайный выбор минимального множества точек
        if len(src_points) < min_points:
            break

        indices = np.random.choice(len(src_points), min_points, replace=False)
        src_sample = src_points[indices]
        dst_sample = dst_points[indices]

        # 2. Оценка параметров аффинного преобразования
        transform = estimate_affine_transform(src_sample, dst_sample)

        # 3. Вычисление ошибок для всех точек
        errors = calculate_reprojection_error(src_points, dst_points, transform)

        # 4. Определение inlier'ов
        inliers = np.where(errors < threshold)[0]

        # 5. Обновление лучшей модели
        if len(inliers) > len(best_inliers):
            best_inliers = inliers
            best_transform = transform

        iterations += 1

    # Оценка финальной модели по всем inlier'ам методом наименьших квадратов
    if len(best_inliers) >= min_points:
        src_inliers = src_points[best_inliers]
        dst_inliers = dst_points[best_inliers]
        best_transform = estimate_affine_transform(src_inliers, dst_inliers)

    return best_transform, best_inliers


def visualize_matches(
    image1, image2, keypoints1, keypoints2, matches, transform, inliers=None
):
    """
    Визуализация сопоставлений с выделением inlier'ов и outlier'ов
    и обводкой объекта полигоном на втором изображении
    """
    fig, ax = plt.subplots(1, 2, figsize=(15, 7))

    ax[0].imshow(image1, cmap="gray")
    ax[0].set_title("Query Image (Box)")

    ax[1].imshow(image2, cmap="gray")
    ax[1].set_title("Test Image (Box in Scene)")

    # Отображаем все ключевые точки
    for kp in keypoints1:
        x, y = kp["coords"]
        ax[0].plot(x, y, "ro", markersize=2)

    for kp in keypoints2:
        x, y = kp["coords"]
        ax[1].plot(x, y, "ro", markersize=2)

    # Отображаем сопоставления
    for i, match in enumerate(matches):
        kp1_idx = match["i"]
        kp2_idx = match["best_j"]

        if kp1_idx < len(keypoints1) and kp2_idx < len(keypoints2):
            x1, y1 = keypoints1[kp1_idx]["coords"]
            x2, y2 = keypoints2[kp2_idx]["coords"]

            color = "green" if (inliers is not None and i in inliers) else "red"
            linewidth = 2 if (inliers is not None and i in inliers) else 0.5

            # Линия соединения
            fig.canvas.draw()
            transFigure = fig.transFigure.inverted()
            coord1 = transFigure.transform(ax[0].transData.transform([x1, y1]))
            coord2 = transFigure.transform(ax[1].transData.transform([x2, y2]))

            line = plt.Line2D(
                (coord1[0], coord2[0]),
                (coord1[1], coord2[1]),
                transform=fig.transFigure,
                color=color,
                linewidth=linewidth,
                alpha=0.7,
            )
            fig.lines.append(line)

    # Отрисовка полигона на втором изображении
    if transform is not None:
        # Получаем углы объекта с первого изображения
        h, w = image1.shape
        corners = np.array(
            [
                [0, 0, 1],  # левый верхний
                [w - 1, 0, 1],  # правый верхний
                [w - 1, h - 1, 1],  # правый нижний
                [0, h - 1, 1],  # левый нижний
            ]
        )

        # Преобразуем углы с помощью аффинного преобразования
        # Правильное умножение матриц: (2,3) x (4,3)^T = (2,4)
        transformed_corners = (transform @ corners.T).T

        # Рисуем полигон (замыкаем контур, добавляя первую точку в конец)
        polygon_points = np.vstack([transformed_corners, transformed_corners[0]])
        ax[1].plot(
            polygon_points[:, 0],
            polygon_points[:, 1],
            "b-",
            linewidth=3,
            label="Detected Object",
        )

        # Альтернативный вариант с Polygon (более красивый)
        polygon = plt.Polygon(
            transformed_corners[:, :2],
            fill=False,
            edgecolor="blue",
            linewidth=3,
            label="Detected Object",
        )
        ax[1].add_patch(polygon)

        # Отмечаем углы полигона
        ax[1].plot(
            transformed_corners[:, 0],
            transformed_corners[:, 1],
            "bo",
            markersize=8,
            markerfacecolor="yellow",
        )

    ax[1].legend()
    plt.tight_layout()
    plt.show()


def transform_keypoints(keypoints, transform):
    """
    Применение аффинного преобразования к ключевым точкам
    """
    if transform is None:
        return []

    transformed_kps = []
    for kp in keypoints:
        x, y = kp["coords"]
        point = np.array([x, y, 1])
        transformed = transform @ point.reshape(3, 1)
        new_x, new_y = transformed[0, 0], transformed[1, 0]
        transformed_kps.append(
            {"coords": (new_x, new_y), "angle": kp["angle"], "size": kp["size"]}
        )

    return transformed_kps


if __name__ == "__main__":

    scene_image = Image.open("4 GRADE/Files/box_in_scene.png")
    X, Y = scene_image.size
    new_size = (int(X * 1.75), int(Y * 1.75))
    resized_box = scene_image.resize(new_size)
    resized_box.save("4 GRADE/Files/scene_resized.png")

    box_image = np.array(Image.open("4 GRADE/Files/box.png"))
    scene_image = np.array(Image.open("4 GRADE/Files/scene_resized.png"))

    blurred_box = get_blurred_image(image=box_image, filterSize=3)
    blurred_scene = get_blurred_image(image=scene_image, filterSize=5)

    keypoints_box, descriptors_box = ORB_detector(image=blurred_box)
    keypoints_scene, descriptors_scene = ORB_detector(image=blurred_scene)

    descriptor_matches = match_descriptors(
        descriptor1=descriptors_box, descriptor2=descriptors_scene
    )

    LOWE_matches = LOWE_test(descriptor_matches)
    cross_check_matches = Cross_Check_test(
        descriptor1=descriptors_box,
        descriptor2=descriptors_scene,
        LOWE_matches=LOWE_matches,
    )

    print(f"Всего сопоставлений: {len(descriptor_matches)}")
    print(f"После теста Лоу: {len(LOWE_matches)}")
    print(f"После кросс-чека: {len(cross_check_matches)}")

    # Применяем RANSAC для аффинного преобразования
    affine_transform, affine_inliers = RANSAC(
        keypoints_box,
        keypoints_scene,
        cross_check_matches,
        threshold=3.0,
        max_iterations=1000,
    )

    print(f"Аффинное преобразование - Inlier'ов: {len(affine_inliers)}")
    if affine_transform is not None:
        print("Матрица аффинного преобразования:")
        print(affine_transform)
        print(f"Формат матрицы: [[m1, m2, tx], [m3, m4, ty]]")

    # Визуализация результатов
    visualize_matches(
        blurred_box,
        blurred_scene,
        keypoints_box,
        keypoints_scene,
        cross_check_matches,
        affine_transform,
        affine_inliers,
    )
