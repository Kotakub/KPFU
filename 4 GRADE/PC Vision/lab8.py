import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import math
import seaborn as sns

from sklearn.datasets import load_digits
from sklearn.cluster import KMeans
from sklearn.metrics import confusion_matrix, accuracy_score

from lab1 import *
from lab3 import *
from lab5 import *


def calc_magnitude(image):
    Gx = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
    Gy = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float32)

    Ix = use_Sobel_filter(image=image, sobel_part=Gx)
    Iy = use_Sobel_filter(image=image, sobel_part=Gy)

    magnitude = np.sqrt(Ix**2 + Iy**2)
    return magnitude


def main():
    digits = load_digits()
    digit_images = digits.images  # 1797x8x8
    digit_data = digits.data  # 1797x64
    digit_targets = digits.target  # метки 0-9 для изображений | 1797x1
    digit_target_names = digits.target_names  # название меток

    # Считаю гистограммы для изображений
    digit_histograms = np.array(
        [np.histogram(image, bins=16, range=(0, 16))[0] for image in digit_images]
    )

    # Считаю магнитуды для изображений
    digit_magnitudes = np.array(
        [calc_magnitude(image) for image in digit_images]
    ).reshape(1797, -1)

    # Словарь с данными для кластеризации
    clustering_data = {
        "pixel": digit_data,
        "histogram": digit_histograms,
        "magnitude": digit_magnitudes,
    }

    # Словарь для хранения матриц ошибок
    confusion_matrices = {}

    for data_type, data in clustering_data.items():
        print(f"\nДанные: {data_type}")

        n_clusters = 10

        kmeans = KMeans(n_clusters=n_clusters, n_init=10)
        clusters = kmeans.fit_predict(data)

        centroids = kmeans.cluster_centers_
        out_cluster_dist = 0
        count1 = 0
        for i in range(len(centroids)):
            for j in range(i + 1, len(centroids)):
                if i != j:
                    out_cluster_dist += np.linalg.norm(centroids[i] - centroids[j])
                    count1 += 1

        in_cluster_dist = 0
        count2 = 0
        for i in range(len(data)):
            cluster_id = clusters[i]
            centroid = centroids[cluster_id]
            in_cluster_dist += np.linalg.norm(data[i] - centroid)
            count2 += 1

        out_cluster_dist /= count1  # Межкластерное расстояние
        in_cluster_dist /= count2  # Внутрикластерное расстояние
        functional = in_cluster_dist / out_cluster_dist  # Отношение функционалов

        # Создаем словарь для хранения распределения меток по кластерам
        cluster_label_distributions = {}
        for cluster in range(n_clusters):
            indices = np.where(clusters == cluster)[0]
            labels_in_cluster = digit_targets[indices]
            label_counts = np.bincount(labels_in_cluster, minlength=10)
            cluster_label_distributions[cluster] = {
                "labels": list(range(10)),
                "counts": label_counts,
                "total": len(labels_in_cluster),
            }

        # Распределяем метки по кластерам
        mapping = {}
        available_labels = set(range(10))

        cluster_confidence = []
        for cluster in range(n_clusters):
            counts = cluster_label_distributions[cluster]["counts"]
            if np.sum(counts) > 0:
                max_count = np.max(counts)
                confidence = max_count / np.sum(counts)
                cluster_confidence.append((cluster, confidence, np.argmax(counts)))

        cluster_confidence.sort(key=lambda x: x[1], reverse=True)

        # Распределяем метки
        for cluster, confidence, most_common in cluster_confidence:
            if most_common in available_labels:
                mapping[cluster] = int(most_common)
                available_labels.remove(most_common)
            else:
                counts = cluster_label_distributions[cluster]["counts"]
                # Сортируем метки по частоте появления
                label_ranking = np.argsort(counts)[::-1]
                for label in label_ranking:
                    if label in available_labels:
                        mapping[cluster] = label
                        available_labels.remove(label)
                        break

        for cluster in range(n_clusters):
            if cluster not in mapping:
                if available_labels:
                    mapping[cluster] = available_labels.pop()

        print(mapping.items())
        predicted_labels = np.array(
            [mapping[cluster] for cluster in clusters]
        )  # Предсказанные значения

        accuracy = accuracy_score(digit_targets, predicted_labels)  # Точность

        conf_matrix = confusion_matrix(
            digit_targets, predicted_labels
        )  # Матрица ошибок
        confusion_matrices[data_type] = conf_matrix

        print(f"Межкластерное расстояние: {out_cluster_dist:.4f}")
        print(f"Внутрикластерное расстояние: {in_cluster_dist:.4f}")
        print(f"Отношение функционалов: {functional:.4f}")
        print(f"Точность: {accuracy*100:.2f}%")

    # Отображение всех матриц ошибок в одном окне
    fig, axes = plt.subplots(1, 3, figsize=(20, 6))

    data_types = ["pixel", "histogram", "magnitude"]

    for idx, data_type in enumerate(data_types):
        sns.heatmap(
            confusion_matrices[data_type],
            annot=True,
            fmt="d",
            cmap="Blues",
            xticklabels=digit_target_names,
            yticklabels=digit_target_names,
            ax=axes[idx],
        )
        axes[idx].set_xlabel("Предсказанное")
        axes[idx].set_ylabel("Истинное")
        axes[idx].set_title(f"Матрица ошибок: {data_type}")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
