import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import auc

# Параметры распределений
mu_0 = 175  # средний рост футболистов
mu_1 = 195  # средний рост баскетболистов
sigma_0 = 7  # стандартное отклонение для футболистов
sigma_1 = 8  # стандартное отклонение для баскетболистов
n = 1000  # количество образцов каждого класса

# Генерация данных
football_heights = np.random.normal(mu_0, sigma_0, n)
basketball_heights = np.random.normal(mu_1, sigma_1, n)

# Создаем объединенный набор данных с метками (0 - футболист, 1 - баскетболист)
X = np.concatenate([football_heights, basketball_heights])
Y = np.concatenate([np.zeros(n), np.ones(n)])


# Функции для вычисления метрик
def binary_metrics(y_true, y_pred):
    TP = np.sum((y_pred == 1) & (y_true == 1))
    TN = np.sum((y_pred == 0) & (y_true == 0))
    FP = np.sum((y_pred == 1) & (y_true == 0))
    FN = np.sum((y_pred == 0) & (y_true == 1))
    N = TP + TN + FP + FN

    accuracy = (TP + TN) / N

    if (TP + FP) > 0:
        precision = TP / (TP + FP)
    else:
        precision = 0

    if (TP + FN) > 0:
        recall = TP / (TP + FN)
    else:
        recall = 0

    if precision + recall > 0:
        f1 = 2 * (precision * recall) / (precision + recall)

    else:
        f1 = 0

    alpha = FP / (TN + FP)  # ошибка 1-го рода (False Positive Rate)
    beta = FN / (TP + FN)  # ошибка 2-го рода (False Negative Rate)

    return {
        "TP": TP,
        "TN": TN,
        "FP": FP,
        "FN": FN,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
        "Alpha": alpha,
        "Beta": beta,
    }


# Построение ROC кривой
def plot_roc_curve(X, y, max_threshold=250):
    thresholds = np.linspace(0, max_threshold, 1000)
    tpr = []  # True Positive Rate (Recall)
    fpr = []  # False Positive Rate

    best_accuracy = 0
    best_threshold = 0
    best_metrics = None

    for th in thresholds:
        y_pred = (X >= th).astype(int)
        metrics = binary_metrics(y, y_pred)

        tpr.append(metrics["Recall"])
        fpr.append(metrics["Alpha"])

        if metrics["Accuracy"] > best_accuracy:
            best_accuracy = metrics["Accuracy"]
            best_threshold = th
            best_metrics = metrics

    # Вычисляем AUC (Area Under Curve)
    roc_auc = auc(fpr, tpr)

    print(f"Площадь под ROC кривой (AUC): {roc_auc:.4f}")
    print("Метрики для порога с максимальной Accuracy:")
    print(f"Порог: {best_threshold:.2f}")
    for key, value in best_metrics.items():
        print(f"{key}: {value:.4f}")

    # Построение графика
    plt.figure(figsize=(8, 6))
    plt.plot(
        fpr, tpr, color="darkorange", lw=2, label=f"ROC curve (AUC = {roc_auc:.2f})"
    )
    plt.plot([0, 1], [0, 1], color="navy", lw=2, linestyle="--")
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel("False Positive Rate (Alpha)")
    plt.ylabel("True Positive Rate (Recall)")
    plt.title("Receiver Operating Characteristic (ROC) Curve")
    plt.legend(loc="lower right")
    plt.show()

    return best_threshold, best_metrics


# Запускаем анализ
best_threshold, best_metrics = plot_roc_curve(X, Y, max_threshold=250)
