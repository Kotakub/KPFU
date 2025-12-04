import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import math
import cv2  # добавим для удобства отладки
from lab1 import *
from lab3 import *
from lab5 import *


def ORB_detector(image, patch_size: int = 31):
    keypoints_fast = algorithm_FAST(image=image)
    filtered_keypoints = Harris_detector(image=image, keypoints=keypoints_fast)

    filtered_keypoints = sorted(filtered_keypoints, key=lambda kp: kp[2], reverse=True)
    # Ограничиваем количество ключевых точек
    final_keypoints = [(x, y) for x, y, _ in filtered_keypoints[:500]]

    oriented_keypoints = get_orientation(
        image=image, keypoints=final_keypoints, patch_size=patch_size
    )

    point_pairs = generate_point_pairs(n=256)

    valid_keypoints, descriptors = get_descriptor(
        image=image,
        oriented_keypoints=oriented_keypoints,
        point_pairs=point_pairs,
    )

    keypoints_info = []
    valid_descriptors = []

    for i, (x, y, angle) in enumerate(valid_keypoints):
        if i < len(descriptors):
            keypoints_info.append(
                {
                    "coords": (x, y),
                    "angle": angle,
                    "size": patch_size,
                }
            )
            valid_descriptors.append(descriptors[i])

    return keypoints_info, valid_descriptors


def match_descriptors(descriptor1, descriptor2):
    matches = []

    for i, desc1 in enumerate(descriptor1):
        distances = []
        for j, desc2 in enumerate(descriptor2):
            dist = hamming_distance(desc1, desc2)
            distances.append((j, dist))

        if len(distances) >= 2:
            distances.sort(key=lambda dist: dist[1])
            best_idx, best_dist = distances[0]
            second_idx, second_dist = distances[1]

            matches.append(
                {
                    "i": i,
                    "best_j": best_idx,
                    "best_dist": best_dist,
                    "second_dist": second_dist,
                }
            )

    return matches


def hamming_distance(desc1, desc2):
    if len(desc1) != len(desc2):
        return float("inf")

    distance = 0
    for d1, d2 in zip(desc1, desc2):
        if d1 != d2:
            distance += 1

    return distance


def LOWE_test(matches, threshold: float = 0.975):
    print("LOWE_TEST")
    filtered_matches = []
    for match in matches:
        if match["second_dist"] > 0:
            ratio = match["best_dist"] / match["second_dist"]

            if ratio < threshold:
                filtered_matches.append(match)
    return filtered_matches


def Cross_Check_test(descriptor1, descriptor2, LOWE_matches):
    reverse_matches = match_descriptors(
        descriptor1=descriptor2, descriptor2=descriptor1
    )
    cross_check_matches = []
    for lowe_match in LOWE_matches:
        i = lowe_match["i"]
        best_j = lowe_match["best_j"]

        for rev_match in reverse_matches:
            if rev_match["best_j"] == i and rev_match["i"] == best_j:
                cross_check_matches.append(lowe_match)
                break
    return cross_check_matches


def affine_transform(src_points, dst_points):
    A = []
    b = []

    for (x1, y1), (x2, y2) in zip(src_points, dst_points):
        A.append([x1, y1, 1, 0, 0, 0])
        A.append([0, 0, 0, x1, y1, 1])
        b.extend([x2, y2])

    A = np.array(A)
    b = np.array(b)

    try:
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
    transformed_points = apply_affine_transform(src_points, transform)
    errors = np.linalg.norm(transformed_points - dst_points, axis=1)
    return errors


def RANSAC(keypoints1, keypoints2, matches, threshold=5.0, max_iterations=1000):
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

    if len(src_points) < 3:
        return None, []

    src_points = np.array(src_points)
    dst_points = np.array(dst_points)

    best_inliers = []
    best_transform = None
    max_inliers = 0

    iterations = 0
    while iterations < max_iterations:
        indices = np.random.choice(len(src_points), 3, replace=False)
        src_sample = src_points[indices]
        dst_sample = dst_points[indices]

        transform = affine_transform(src_sample, dst_sample)

        if transform is None:
            iterations += 1
            continue

        errors = calculate_reprojection_error(src_points, dst_points, transform)
        inliers = np.where(errors < threshold)[0]

        if len(inliers) > max_inliers:
            max_inliers = len(inliers)
            best_inliers = inliers
            best_transform = transform

        iterations += 1

    if best_transform is not None and len(best_inliers) > 0:
        src_inliers = src_points[best_inliers]
        dst_inliers = dst_points[best_inliers]
        best_transform = affine_transform(src_inliers, dst_inliers)

    return best_transform, best_inliers


def get_box_corners(box_image):
    height, width = box_image.shape[:2]
    corners = np.array(
        [[0, 0], [width, 0], [width, height], [0, height]], dtype=np.float32
    )
    return corners


def draw_matches_and_box(
    box_image, scene_image, keypoints1, keypoints2, matches, transform
):
    fig, axes = plt.subplots(1, 2, figsize=(15, 8))

    axes[0].imshow(box_image, cmap="gray")
    axes[0].set_title("Объект (box.png)")

    # Отмечаем ключевые точки на объекте
    xs = [kp["coords"][0] for kp in keypoints1]
    ys = [kp["coords"][1] for kp in keypoints1]
    axes[0].scatter(
        xs, ys, c="red", s=10, marker="o", edgecolors="white", linewidths=0.5
    )
    axes[0].axis("off")

    axes[1].imshow(scene_image, cmap="gray")
    axes[1].set_title("Сцена с объектом (box_in_scene.png)")

    # Отмечаем ключевые точки на сцене
    xs = [kp["coords"][0] for kp in keypoints2]
    ys = [kp["coords"][1] for kp in keypoints2]
    axes[1].scatter(
        xs, ys, c="red", s=10, marker="o", edgecolors="white", linewidths=0.5
    )
    axes[1].axis("off")

    if transform is not None:
        box_corners = get_box_corners(box_image)
        transformed_corners = apply_affine_transform(box_corners, transform)

        for i in range(len(transformed_corners)):
            start = transformed_corners[i]
            end = transformed_corners[(i + 1) % len(transformed_corners)]
            axes[1].plot([start[0], end[0]], [start[1], end[1]], "g-", linewidth=2)

        axes[1].scatter(
            transformed_corners[:, 0],
            transformed_corners[:, 1],
            c="green",
            s=50,
            marker="s",
        )

        # Отображаем совпадения
        for match in matches[:20]:  # Показываем только первые 20 совпадений
            kp1_idx = match["i"]
            kp2_idx = match["best_j"]

            if kp1_idx < len(keypoints1) and kp2_idx < len(keypoints2):
                x1, y1 = keypoints1[kp1_idx]["coords"]
                x2, y2 = keypoints2[kp2_idx]["coords"]

                # Линия от точки на объекте к соответствующей точке на сцене
                axes[1].plot(
                    [x2, transformed_corners.mean(axis=0)[0]],
                    [y2, transformed_corners.mean(axis=0)[1]],
                    "y-",
                    linewidth=0.5,
                    alpha=0.5,
                )

    plt.tight_layout()
    plt.show()


def visualize_matches_with_lines(
    box_image, scene_image, keypoints1, keypoints2, matches
):
    fig = plt.figure(figsize=(15, 8))

    # Создаем композитное изображение
    h1, w1 = box_image.shape
    h2, w2 = scene_image.shape

    max_h = max(h1, h2)
    composite = np.ones((max_h, w1 + w2 + 20), dtype=np.uint8) * 255

    composite[:h1, :w1] = box_image
    composite[:h2, w1 + 20 : w1 + w2 + 20] = scene_image

    plt.imshow(composite, cmap="gray")
    plt.title("Сопоставления ключевых точек")

    # Отмечаем ключевые точки на объекте
    xs1 = [kp["coords"][0] for kp in keypoints1]
    ys1 = [kp["coords"][1] for kp in keypoints1]
    plt.scatter(xs1, ys1, c="red", s=20, marker="o", edgecolors="white", linewidths=0.5)

    # Отмечаем ключевые точки на сцене
    xs2 = [kp["coords"][0] for kp in keypoints2]
    ys2 = [kp["coords"][1] for kp in keypoints2]
    plt.scatter(
        [x + w1 + 20 for x in xs2],
        ys2,
        c="red",
        s=20,
        marker="o",
        edgecolors="white",
        linewidths=0.5,
    )

    # Рисуем линии совпадений
    for match in matches[:30]:  # Показываем только первые 30 совпадений
        kp1_idx = match["i"]
        kp2_idx = match["best_j"]

        if kp1_idx < len(keypoints1) and kp2_idx < len(keypoints2):
            x1, y1 = keypoints1[kp1_idx]["coords"]
            x2, y2 = keypoints2[kp2_idx]["coords"]

            plt.plot([x1, x2 + w1 + 20], [y1, y2], "y-", linewidth=0.5, alpha=0.7)

    plt.axis("off")
    plt.tight_layout()
    plt.show()


def visualize_keypoints(image, keypoints, title="Keypoints"):
    """Визуализация ключевых точек на изображении"""
    plt.figure(figsize=(10, 8))
    plt.imshow(image, cmap="gray")

    xs = [kp["coords"][0] for kp in keypoints]
    ys = [kp["coords"][1] for kp in keypoints]

    plt.scatter(
        xs, ys, c="red", s=30, marker="o", edgecolors="white", linewidths=0.5, alpha=0.7
    )
    plt.title(f"{title} ({len(keypoints)} точек)")
    plt.axis("off")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    # Загружаем изображения
    box_image = Image.open("4 GRADE/Files/box.png").convert("L")
    scene_image = Image.open("4 GRADE/Files/box_in_scene.png").convert("L")

    print(f"Размер box.png: {box_image.size}")
    print(f"Размер box_in_scene.png: {scene_image.size}")

    # Преобразуем в numpy массивы
    box_array = np.array(box_image)
    scene_array = np.array(scene_image)

    # Применяем небольшое размытие для уменьшения шума
    blurred_box = get_blurred_image(image=box_array, filterSize=3)
    blurred_scene = get_blurred_image(image=scene_array, filterSize=3)

    # Детектируем ключевые точки
    print("\nДетектируем ключевые точки на объекте...")
    keypoints_box, descriptors_box = ORB_detector(image=blurred_box, patch_size=31)
    print(f"Найдено ключевых точек на объекте: {len(keypoints_box)}")

    print("\nДетектируем ключевые точки на сцене...")
    keypoints_scene, descriptors_scene = ORB_detector(
        image=blurred_scene, patch_size=31
    )
    print(f"Найдено ключевых точек на сцене: {len(keypoints_scene)}")

    # Визуализация ключевых точек
    visualize_keypoints(box_array, keypoints_box, "Ключевые точки на объекте")
    visualize_keypoints(scene_array, keypoints_scene, "Ключевые точки на сцене")

    # Сопоставление дескрипторов
    print("\nСопоставляем дескрипторы...")
    descriptor_matches = match_descriptors(
        descriptor1=descriptors_box, descriptor2=descriptors_scene
    )
    print(f"Все сопоставления: {len(descriptor_matches)}")

    # Тест Lowe
    print("\nПрименяем тест Lowe...")
    LOWE_matches = LOWE_test(descriptor_matches, threshold=0.97)
    print(f"Сопоставления после теста Lowe: {len(LOWE_matches)}")

    # Cross Check
    print("\nПрименяем Cross Check...")
    cross_check_matches = Cross_Check_test(
        descriptor1=descriptors_box,
        descriptor2=descriptors_scene,
        LOWE_matches=LOWE_matches,
    )
    print(f"Сопоставления после Cross Check: {len(cross_check_matches)}")

    if len(cross_check_matches) < 3:
        print("\nОШИБКА: Слишком мало совпадений для RANSAC!")
        print("Возможные причины:")
        print("1. Объекта нет на сцене")
        print("2. Параметры детектора слишком строгие")
        print("3. Проблема с дескрипторами")

        # Показываем что есть
        fig, axes = plt.subplots(1, 2, figsize=(15, 8))
        axes[0].imshow(box_array, cmap="gray")
        axes[0].set_title(f"Объект ({len(keypoints_box)} точек)")
        axes[0].axis("off")

        axes[1].imshow(scene_array, cmap="gray")
        axes[1].set_title(f"Сцена ({len(keypoints_scene)} точек)")
        axes[1].axis("off")
        plt.show()

    else:
        # RANSAC
        print("\nПрименяем RANSAC...")
        transform, inliers = RANSAC(
            keypoints_box,
            keypoints_scene,
            cross_check_matches,
            threshold=10.0,  # Увеличиваем порог для большей гибкости
            max_iterations=2000,
        )

        if transform is not None:
            print(f"\nУСПЕХ: Найдено {len(inliers)} инлайнеров")
            print(f"Матрица преобразования:\n{transform}")

            # Проверяем преобразование
            box_corners = get_box_corners(box_array)
            transformed_corners = apply_affine_transform(box_corners, transform)

            print(f"\nУглы объекта на сцене:")
            for i, corner in enumerate(transformed_corners):
                print(f"Угол {i}: {corner}")

            # Визуализация
            draw_matches_and_box(
                box_array,
                scene_array,
                keypoints_box,
                keypoints_scene,
                cross_check_matches,
                transform,
            )

            visualize_matches_with_lines(
                box_array,
                scene_array,
                keypoints_box,
                keypoints_scene,
                cross_check_matches,
            )
        else:
            print("\nНе удалось найти преобразование")

            # Показываем совпадения без преобразования
            visualize_matches_with_lines(
                box_array,
                scene_array,
                keypoints_box,
                keypoints_scene,
                cross_check_matches,
            )
