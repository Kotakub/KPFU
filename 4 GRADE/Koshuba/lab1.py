import numpy as np
import matplotlib.pyplot as plt
import matplotlib as mpl

# Устанавливаем стиль для лучшей визуализации
plt.style.use("default")
mpl.rcParams["font.family"] = "DejaVu Sans"

# 1. Вычисляем c_i по формуле
n = 10
k_i = np.arange(1, n + 1)
c_i = 5 + 2 * np.sin(k_i * 3)

print("Шаг 1 - Вычисленные c_i:")
for i, val in enumerate(c_i, 1):
    print(f"c_{i} = {val:.4f}")

# 2. Генерируем случайные β_i в диапазоне [5; 10]
np.random.seed(42)  # для воспроизводимости
beta_i = np.random.uniform(5, 10, n)

print(f"\nШаг 2 - Случайные β_i:")
for i, val in enumerate(beta_i, 1):
    print(f"β_{i} = {val:.4f}")

# 3. Сортируем c_i по возрастанию -> получаем p_i
sorted_indices = np.argsort(c_i)
p_i = c_i[sorted_indices]
beta_sorted = beta_i[sorted_indices]

print(f"\nШаг 3 - Отсортированные p_i:")
for i, val in enumerate(p_i, 1):
    print(f"p_{i} = {val:.4f}")

print(f"\nШаг 3 - Отсортированные β_i:")
for i, val in enumerate(beta_sorted, 1):
    print(f"β_{i} = {val:.4f}")


# 4. Строим график "лестницу"
cumulative_beta = np.cumsum(beta_sorted)
b = 30  # ограничение


print(f"\nШаг 4 - Накопительная сумма β_i:")
for i, val in enumerate(cumulative_beta, 1):
    print(f"Сумма до p_{i} = {val:.4f}")

# 5-6. Находим пересечение с ограничением b=30 и определяем λ
lambda_index = np.searchsorted(cumulative_beta, b)
if lambda_index < n:
    lambda_val = p_i[lambda_index]
else:
    lambda_val = p_i[-1]

print(f"\nШаги 5-6:")
print(f"Пересечение на ступеньке: {lambda_index}")
print(f"λ = {lambda_val:.4f}")

# 7-8. Формируем вектор x*
x_star = np.zeros(n)
for i in range(n):
    original_index = sorted_indices[i]
    if i < lambda_index:
        x_star[original_index] = beta_sorted[i]
    elif i == lambda_index:
        # Вычисляем, сколько успеют продать на граничной ступеньке
        previous_sum = cumulative_beta[i - 1] if i > 0 else 0
        remaining = b - previous_sum
        x_star[original_index] = remaining
    else:
        x_star[original_index] = 0

print(f"\nШаги 7-8 - Вектор x*:")
for i, val in enumerate(x_star, 1):
    print(f"x*_{i} = {val:.4f}")

# Визуализация
plt.figure(figsize=(12, 8))

# График лестницы
plt.step(
    np.arange(1, n + 1),
    cumulative_beta,
    where="post",
    linewidth=3,
    label="Накопительная сумма β_i",
)
plt.axhline(y=b, color="red", linestyle="--", linewidth=2, label=f"Ограничение b={b}")

# Отмечаем точку пересечения
if lambda_index < n:
    plt.axvline(
        x=lambda_index + 1,
        color="green",
        linestyle=":",
        linewidth=2,
        label=f"λ = p_{lambda_index + 1}",
    )
    plt.plot(lambda_index + 1, b, "ro", markersize=10, markerfacecolor="red")

# Настройки графика
plt.xlabel("p_i (отсортированные c_i)", fontsize=12)
plt.ylabel("Накопительная сумма β_i", fontsize=12)
plt.title('График "лестницы" с ограничением', fontsize=14)
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(range(1, n + 1))
plt.ylim(0, max(cumulative_beta) + 5)

# Дополнительная информация на графике
plt.text(0.5, b + 1, f"λ = {lambda_val:.4f}", fontsize=10, color="green")

plt.tight_layout()
plt.show()

# Вывод подробных результатов
print(f"\n=== РЕЗУЛЬТАТЫ ===")
print(f"Исходные c_i: {[f'{x:.4f}' for x in c_i]}")
print(f"Отсортированные p_i: {[f'{x:.4f}' for x in p_i]}")
print(f"Случайные β_i: {[f'{x:.4f}' for x in beta_i]}")
print(f"Вектор решения x*: {[f'{x:.4f}' for x in x_star]}")
print(f"Общий объем продаж: {sum(x_star):.4f}")
