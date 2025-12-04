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

        if len(inliers) > len(best_inliers):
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
    axes[0].axis("off")

    axes[1].imshow(scene_image, cmap="gray")
    axes[1].set_title("Сцена с объектом (box_in_scene.png)")
    axes[1].axis("off")

    for match in matches:
        kp1_idx = match["i"]
        kp2_idx = match["best_j"]

        if kp1_idx < len(keypoints1) and kp2_idx < len(keypoints2):
            x1, y1 = keypoints1[kp1_idx]["coords"]
            x2, y2 = keypoints2[kp2_idx]["coords"]

            axes[0].scatter(
                x1, y1, c="red", s=20, marker="o", edgecolors="white", linewidths=0.5
            )
            axes[1].scatter(
                x2, y2, c="red", s=20, marker="o", edgecolors="white", linewidths=0.5
            )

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

    plt.tight_layout()
    plt.show()


def visualize_matches_with_lines(
    box_image, scene_image, keypoints1, keypoints2, matches
):
    fig = plt.figure(figsize=(15, 8))

    ax = fig.add_subplot(111)
    ax.imshow(scene_image, cmap="gray")
    ax.set_title("Сопоставления ключевых точек")
    ax.axis("off")

    offset_x = scene_image.shape[1] + 10

    composite_image = (
        np.ones(
            (
                max(box_image.shape[0], scene_image.shape[0]),
                box_image.shape[1] + scene_image.shape[1] + 10,
            ),
            dtype=np.uint8,
        )
        * 255
    )

    h1, w1 = box_image.shape
    h2, w2 = scene_image.shape

    composite_image[:h1, :w1] = box_image
    composite_image[:h2, w1 + 10 : w1 + 10 + w2] = scene_image

    plt.imshow(composite_image, cmap="gray")

    for match in matches[:30]:
        kp1_idx = match["i"]
        kp2_idx = match["best_j"]

        if kp1_idx < len(keypoints1) and kp2_idx < len(keypoints2):
            x1, y1 = keypoints1[kp1_idx]["coords"]
            x2, y2 = keypoints2[kp2_idx]["coords"]

            plt.scatter(
                x1, y1, c="red", s=30, marker="o", edgecolors="white", linewidths=0.5
            )
            plt.scatter(
                x2 + w1 + 10,
                y2,
                c="red",
                s=30,
                marker="o",
                edgecolors="white",
                linewidths=0.5,
            )

            plt.plot([x1, x2 + w1 + 10], [y1, y2], "y-", linewidth=0.5, alpha=0.7)

    plt.title("Сопоставления ключевых точек между изображениями")
    plt.axis("off")
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    box_image = Image.open("4 GRADE/Files/box.png").convert("L")

    X, Y = box_image.size
    new_size = (X * 2, Y * 2)
    resized_box = box_image.resize(new_size)

    # Сохраняем результат
    resized_box.save("4 GRADE/Files/box_resized.png")

    box_image = np.array(Image.open("4 GRADE/Files/box_resized.png").convert("L"))
    scene_image = np.array(Image.open("4 GRADE/Files/box_in_scene.png").convert("L"))

    blurred_box = get_blurred_image(image=box_image, filterSize=3)
    blurred_scene = get_blurred_image(image=scene_image, filterSize=3)

    keypoints_box, descriptors_box = ORB_detector(image=blurred_box, patch_size=31)
    keypoints_scene, descriptors_scene = ORB_detector(
        image=blurred_scene, patch_size=31
    )

    print(f"Найдено ключевых точек на объекте: {len(keypoints_box)}")
    print(f"Найдено ключевых точек на сцене: {len(keypoints_scene)}")

    descriptor_matches = match_descriptors(
        descriptor1=descriptors_box, descriptor2=descriptors_scene
    )
    print(f"Все сопоставления: {len(descriptor_matches)}")

    LOWE_matches = LOWE_test(descriptor_matches)
    print(f"Сопоставления после теста Lowe: {len(LOWE_matches)}")

    cross_check_matches = Cross_Check_test(
        descriptor1=descriptors_box,
        descriptor2=descriptors_scene,
        LOWE_matches=LOWE_matches,
    )
    print(f"Сопоставления после Cross Check: {len(cross_check_matches)}")

    transform, inliers = RANSAC(
        keypoints_box,
        keypoints_scene,
        cross_check_matches,
        threshold=5.0,
        max_iterations=1000,
    )

    if transform is not None:

        draw_matches_and_box(
            box_image,
            scene_image,
            keypoints_box,
            keypoints_scene,
            cross_check_matches,
            transform,
        )

        visualize_matches_with_lines(
            box_image, scene_image, keypoints_box, keypoints_scene, cross_check_matches
        )
    else:
        print("Не удалось найти преобразование")

        fig, axes = plt.subplots(1, 2, figsize=(15, 8))
        axes[0].imshow(box_image, cmap="gray")
        axes[0].set_title("Объект")
        axes[0].axis("off")

        axes[1].imshow(scene_image, cmap="gray")
        axes[1].set_title("Сцена")
        axes[1].axis("off")
        plt.show()
