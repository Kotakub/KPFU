import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import auc

# Параметры распределений
mu_0 = 175  # футболистs
mu_1 = 195  # баскетболистs
sigma_0 = 7  # стандартное отклонение для футболистов
sigma_1 = 8  # стандартное отклонение для баскетболистов
n = 1000


football_heights = np.random.normal(mu_0, sigma_0, n)
basketball_heights = np.random.normal(mu_1, sigma_1, n)


X = np.concatenate([football_heights, basketball_heights])
Y = np.concatenate([np.zeros(n), np.ones(n)])


# Функции для вычисления метрик
def binary_metrics(y_true, y_pred, t):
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

    alpha = FP / (TN + FP)
    beta = FN / (TP + FN)

    return {
        "t": t,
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


T = 250

tpr = []
fpr = []

best_accuracy = 0
best_metrics = {}

for t in range(T):
    y_pred = (X >= t).astype(int)
    metrics = binary_metrics(Y, y_pred, t)

    tpr.append(metrics["Recall"])
    fpr.append(metrics["Alpha"])

    if metrics["Accuracy"] > best_accuracy:
        best_accuracy = metrics["Accuracy"]
        best_metrics = metrics

roc_auc = auc(fpr, tpr)

print(f"Площадь под ROC кривой (AUC): {roc_auc:.4f}")
print("Метрики для порога с максимальной Accuracy:")
print(f"Порог: {best_metrics["t"]:.2f}")
for key, value in best_metrics.items():
    print(f"{key}: {value:.4f}")

# Построение графика
plt.figure(figsize=(8, 6))
plt.plot(fpr, tpr, color="darkorange", lw=2, label=f"ROC curve (AUC = {roc_auc:.2f})")
plt.plot([0, 1], [0, 1], color="navy", lw=2, linestyle="--")
plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel("False Positive Rate (Alpha)")
plt.ylabel("True Positive Rate (Recall)")
plt.title("Receiver Operating Characteristic (ROC) Curve")
plt.legend(loc="lower right")
plt.show()
