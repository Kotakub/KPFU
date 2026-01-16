import torch.nn as nn
import torch.optim as optim
import matplotlib.pyplot as plt
import seaborn as sns

from torch.utils.data import DataLoader, TensorDataset
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
import torch
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, confusion_matrix


class VGG(nn.Module):
    def __init__(self):
        super(VGG, self).__init__()
        kernel_size = 3
        self.conv1 = nn.Conv2d(1, 8, kernel_size=kernel_size, padding=kernel_size // 2)
        self.conv2 = nn.Conv2d(8, 8, kernel_size=kernel_size, padding=kernel_size // 2)
        self.pool1 = nn.MaxPool2d(kernel_size=2, stride=2)

        self.conv3 = nn.Conv2d(8, 10, kernel_size=kernel_size, padding=kernel_size // 2)
        self.conv4 = nn.Conv2d(
            10, 16, kernel_size=kernel_size, padding=kernel_size // 2
        )
        self.conv5 = nn.Conv2d(
            16, 16, kernel_size=kernel_size, padding=kernel_size // 2
        )
        self.pool2 = nn.MaxPool2d(kernel_size=2, stride=2)

        self.fc1 = nn.Linear(16 * 2 * 2, 100)
        self.fc2 = nn.Linear(100, 10)

        self.relu = nn.ReLU()

    def forward(self, x):
        x = self.relu(self.conv1(x))
        x = self.relu(self.conv2(x))
        x = self.pool1(x)

        x = self.relu(self.conv3(x))
        x = self.relu(self.conv4(x))
        x = self.relu(self.conv5(x))
        x = self.pool2(x)

        x = x.view(x.size(0), -1)

        x = self.relu(self.fc1(x))
        x = self.fc2(x)
        return x


if __name__ == "__main__":
    digits = load_digits()
    X = digits.data
    y = digits.target

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    X_temp, X_train, y_temp, y_train = train_test_split(
        X_scaled, y, test_size=0.8, random_state=42, stratify=y
    )
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp, y_temp, test_size=0.6, random_state=42, stratify=y_temp
    )

    X_train_tensor = torch.FloatTensor(X_train).reshape(-1, 1, 8, 8)  # (N, C, H, W)
    X_val_tensor = torch.FloatTensor(X_val).reshape(-1, 1, 8, 8)
    X_test_tensor = torch.FloatTensor(X_test).reshape(-1, 1, 8, 8)

    y_train_tensor = torch.LongTensor(y_train)
    y_val_tensor = torch.LongTensor(y_val)
    y_test_tensor = torch.LongTensor(y_test)

    batch_size = 32
    train_dataset = TensorDataset(X_train_tensor, y_train_tensor)
    val_dataset = TensorDataset(X_val_tensor, y_val_tensor)
    test_dataset = TensorDataset(X_test_tensor, y_test_tensor)

    train_loader = DataLoader(dataset=train_dataset, batch_size=batch_size)
    val_loader = DataLoader(dataset=val_dataset, batch_size=batch_size)
    test_loader = DataLoader(dataset=test_dataset, batch_size=batch_size)

    model = VGG()
    point_func = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    iterations = 50
    train_losses = []
    val_losses = []
    val_accuracies = []

    for _ in range(iterations):
        model.train()

        total_loss = 0.0
        for inputs, labels in train_loader:
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = point_func(outputs, labels)
            loss.backward()
            optimizer.step()

            total_loss += loss.item()

        train_loss = total_loss / len(train_loader)
        train_losses.append(train_loss)

        model.eval()
        val_loss = 0.0
        val_predictions = []
        val_labels = []

        with torch.no_grad():
            for inputs, labels in val_loader:
                outputs = model(inputs)
                loss = point_func(outputs, labels)
                val_loss += loss.item()

                _, predictions = torch.max(outputs.data, 1)
                val_predictions.extend(predictions)
                val_labels.extend(labels)

        val_loss = val_loss / len(val_loader)
        val_accuracy = accuracy_score(val_labels, val_predictions)

        if val_accuracy > 0.95:
            break

        val_losses.append(val_loss)
        val_accuracies.append(val_accuracy)

    model.eval()
    test_predictions = []
    test_labels = []

    with torch.no_grad():
        for inputs, labels in test_loader:
            outputs = model(inputs)
            _, predictions = torch.max(outputs.data, 1)

            test_predictions.extend(predictions)
            test_labels.extend(labels)

    accuracy = accuracy_score(test_labels, test_predictions)  # Точность
    print(f"Точность: {accuracy * 100:.2f}%")

    conf_matrix = confusion_matrix(test_labels, test_predictions)  # Матрица ошибок

    plt.figure(figsize=(10, 8))
    sns.heatmap(
        conf_matrix,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=digits.target_names,
        yticklabels=digits.target_names,
    )
    plt.title("Матрица ошибок")
    plt.ylabel("Истина")
    plt.xlabel("Предположение")
    plt.show()

    # Визуализация процесса обучения
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

    ax1.plot(train_losses, label="Ошибки при обучении")
    ax1.plot(val_losses, label="Ошибки при валидации")
    ax1.set_xlabel("Итерация ")
    ax1.set_ylabel("Ошибка")
    ax1.set_title("Ошибки при обучении и валидации")
    ax1.legend()
    ax1.grid(True)

    ax2.plot(val_accuracies, label="Ошибки при валидации", color="orange")
    ax2.set_xlabel("Итерация")
    ax2.set_ylabel("Точность")
    ax2.set_title("Точность валидации")
    ax2.legend()
    ax2.grid(True)

    plt.tight_layout()
    plt.show()
