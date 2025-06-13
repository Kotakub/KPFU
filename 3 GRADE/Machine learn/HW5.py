import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, confusion_matrix
import seaborn as sns


class SoftmaxRegression:
    def __init__(self, n_classes, n_features, learning_rate=0.01, random_seed=None):
        self.n_classes = n_classes
        self.n_features = n_features
        self.learning_rate = learning_rate
        self.random_seed = random_seed
        self.W = None
        self.b = None
        self.loss_history = []
        self.train_acc_history = []
        self.val_acc_history = []

    def _init_params(self):
        if self.random_seed is not None:
            np.random.seed(self.random_seed)
        # Инициализация весов небольшими случайными значениями
        self.W = np.random.randn(self.n_classes, self.n_features) * 0.01
        self.b = np.zeros((self.n_classes, 1))

    def _softmax(self, z):
        # Стабилизация softmax для избежания переполнения
        e_z = np.exp(z - np.max(z, axis=0, keepdims=True))
        return e_z / np.sum(e_z, axis=0, keepdims=True)

    def _one_hot(self, y):
        # Преобразование меток в one-hot encoding
        one_hot = np.zeros((self.n_classes, y.shape[0]))
        one_hot[y, np.arange(y.shape[0])] = 1
        return one_hot

    def _cross_entropy(self, y_true, y_pred):
        # Вычисление кросс-энтропии с защитой от log(0)
        epsilon = 1e-15
        y_pred = np.clip(y_pred, epsilon, 1 - epsilon)
        return -np.mean(np.sum(y_true * np.log(y_pred), axis=0))

    def fit(self, X_train, y_train, X_val, y_val, n_iters=1000, print_every=100):
        # Инициализация параметров
        self._init_params()

        # Преобразование меток в one-hot encoding
        y_train_onehot = self._one_hot(y_train)
        y_val_onehot = self._one_hot(y_val)

        for i in range(n_iters):
            # Прямое распространение
            z = np.dot(self.W, X_train.T) + self.b
            y_pred = self._softmax(z)

            # Обратное распространение (вычисление градиентов)
            grad_W = np.dot((y_pred - y_train_onehot), X_train) / X_train.shape[0]
            grad_b = np.mean(y_pred - y_train_onehot, axis=1, keepdims=True)

            # Обновление параметров
            self.W -= self.learning_rate * grad_W
            self.b -= self.learning_rate * grad_b

            # Вычисление потерь и точности
            if i % print_every == 0 or i == n_iters - 1:
                # Потери на обучающей выборке
                train_loss = self._cross_entropy(y_train_onehot, y_pred)
                self.loss_history.append(train_loss)

                # Точность на обучающей выборке
                train_pred = self.predict(X_train)
                train_acc = accuracy_score(y_train, train_pred)
                self.train_acc_history.append(train_acc)

                # Точность на валидационной выборке
                val_pred = self.predict(X_val)
                val_acc = accuracy_score(y_val, val_pred)
                self.val_acc_history.append(val_acc)

                if i % print_every == 0:
                    print(
                        f"Iteration {i}: Train Loss = {train_loss:.4f}, "
                        f"Train Acc = {train_acc:.4f}, Val Acc = {val_acc:.4f}"
                    )

    def predict(self, X):
        z = np.dot(self.W, X.T) + self.b
        y_pred = self._softmax(z)
        return np.argmax(y_pred, axis=0)

    def plot_training_history(self):
        # График функции потерь
        plt.figure(figsize=(12, 5))
        plt.subplot(1, 2, 1)
        plt.plot(self.loss_history)
        plt.title("Training Loss")
        plt.xlabel("Iteration (x100)")
        plt.ylabel("Loss")

        # График точности
        plt.subplot(1, 2, 2)
        plt.plot(self.train_acc_history, label="Train Accuracy")
        plt.plot(self.val_acc_history, label="Validation Accuracy")
        plt.title("Accuracy")
        plt.xlabel("Iteration (x100)")
        plt.ylabel("Accuracy")
        plt.legend()

        plt.tight_layout()
        plt.show()


def standardize(X):
    # Стандартизация данных
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    return (X - mean) / (
        std + 1e-10
    )  # Добавляем небольшое значение для избежания деления на 0


def main():
    # Загрузка датасета
    digits = load_digits()
    X = digits.data
    y = digits.target
    print(X)
    print(y)
    # Стандартизация данных
    X = standardize(X)

    # Разделение на обучающую и валидационную выборки
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Создание и обучение модели
    model = SoftmaxRegression(
        n_classes=10, n_features=X.shape[1], learning_rate=0.1, random_seed=42
    )
    model.fit(X_train, y_train, X_val, y_val, n_iters=1000, print_every=100)

    # Визуализация процесса обучения
    model.plot_training_history()

    # Оценка модели на валидационной выборке
    val_pred = model.predict(X_val)
    val_acc = accuracy_score(y_val, val_pred)
    print(f"\nFinal Validation Accuracy: {val_acc:.4f}")

    # Confusion matrix
    cm = confusion_matrix(y_val, val_pred)
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=digits.target_names,
        yticklabels=digits.target_names,
    )
    plt.title("Confusion Matrix")
    plt.xlabel("Predicted Label")
    plt.ylabel("True Label")
    plt.show()


if __name__ == "__main__":
    main()
