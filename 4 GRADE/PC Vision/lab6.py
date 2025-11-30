import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import math
from lab1 import *
from lab3 import *
from lab5 import *


def ORB_detector(image, patch_size: int = 31):
    keypoints_fast = algorithm_FAST(image=image)
    filtered_keypoints = Harris_detector(image=image, keypoints=keypoints_fast)

    filtered_keypoints = sorted(filtered_keypoints, key=lambda kp: kp[2], reverse=True)
    final_keypoints = [(x, y) for x, y, _ in filtered_keypoints[:200]]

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
                    "size": 31,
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

        if len(distances) >= 1:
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


def LOWE_test(matches, threshold: int = 0.99):
    filtered_matches = []
    for match in matches:
        if match["second_dist"] > 0:  # Избегаем деления на ноль
            ratio = match["best_dist"] / match["second_dist"]
            if ratio < threshold:
                filtered_matches.append(match)
        else:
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

        # Проверяем обратное сопоставление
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

    best_inliers = []
    best_transform = None

    iterations = 0
    while iterations < max_iterations:
        # 1. Случайный выбор минимального множества точек

        indices = np.random.choice(len(src_points), 3, replace=False)
        src_sample = src_points[indices]
        dst_sample = dst_points[indices]

        # 2. Оценка параметров аффинного преобразования
        transform = affine_transform(src_sample, dst_sample)

        # 3. Вычисление ошибок для всех точек
        errors = calculate_reprojection_error(src_points, dst_points, transform)

        # 4. Определение inlier'ов
        inliers = np.where(errors < threshold)[0]

        # 5. Обновление лучшей модели
        if len(inliers) > len(best_inliers):
            best_inliers = inliers
            best_transform = transform

        iterations += 1

    src_inliers = src_points[best_inliers]
    dst_inliers = dst_points[best_inliers]
    best_transform = affine_transform(src_inliers, dst_inliers)

    return best_transform, best_inliers


if __name__ == "__main__":
    box_image = np.array(Image.open("4 GRADE/Files/box.png"))
    scene_image = np.array(Image.open("4 GRADE/Files/box_in_scene.png"))

    blurred_box = get_blurred_image(image=box_image, filterSize=3)
    blurred_scene = get_blurred_image(image=scene_image, filterSize=3)

    keypoints_box, descriptors_box = ORB_detector(image=blurred_box, patch_size=10)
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

    print(len(LOWE_matches))
    print(len(cross_check_matches))
