import random
import pandas as pd


def generate_table(n=4, s=6):
    # Инициализация таблицы
    table = [[0] * (s + 1) for _ in range(n)]

    # Заполнение таблицы
    for j in range(1, s + 1):  # по столбцам (количество ресурса)
        column_values = []

        for i in range(n):  # по строкам (предприятия)
            # Минимальное значение - предыдущее значение в этой строке
            min_val = table[i][j - 1]
            # Максимальное значение - предыдущее значение + 5
            max_val = min_val + 5

            # Генерируем случайное значение в диапазоне
            new_value = (
                random.randint(min_val + 1, max_val)
                if min_val + 1 <= max_val
                else min_val + 1
            )

            # Проверяем, чтобы в столбце не было более 2 одинаковых значений
            same_count = column_values.count(new_value)
            attempts = 0
            while same_count >= 2 and attempts < 20:
                new_value = (
                    random.randint(min_val + 1, max_val)
                    if min_val + 1 <= max_val
                    else min_val + 1
                )
                same_count = column_values.count(new_value)
                attempts += 1

            table[i][j] = new_value
            column_values.append(new_value)

    return table


def print_table(table):
    print("\n" + "=" * 60)
    print("СГЕНЕРИРОВАННАЯ ТАБЛИЦА ДОХОДОВ")
    print("=" * 60)

    headers = ["Предпр.\\Ресурсы"] + [f"{x} ед." for x in range(len(table[0]))]
    print("| {:15} |".format(headers[0]), end="")
    for header in headers[1:]:
        print(" {:^8} |".format(header), end="")
    print("\n" + "-" * (16 + 11 * len(headers[1:])))

    for i, row in enumerate(table):
        print("| {:15} |".format(f"Предприятие {i+1}"), end="")
        for val in row:
            print(" {:^8} |".format(val), end="")
        print()


def solve_step_by_step(table, total_resources=6):
    n = len(table)  # количество предприятий

    print("\n" + "=" * 80)
    print("ШАГ 1: ИНИЦИАЛИЗАЦИЯ ТАБЛИЦЫ ДИНАМИЧЕСКОГО ПРОГРАММИРОВАНИЯ")
    print("=" * 80)

    # dp[k][r] - максимальный доход при распределении r ресурсов на первые k предприятий
    dp = [[0] * (total_resources + 1) for _ in range(n + 1)]
    # path[k][r] - распределение ресурсов, дающее максимальный доход
    path = [[[] for _ in range(total_resources + 1)] for _ in range(n + 1)]

    print("Таблица dp[k][r] (доходы):")
    df_dp = pd.DataFrame(dp)
    df_dp.columns = [f"r={i}" for i in range(total_resources + 1)]
    df_dp.index = [f"k={i}" for i in range(n + 1)]
    print(df_dp)

    print("\n" + "=" * 80)
    print("ШАГ 2: ЗАПОЛНЕНИЕ ТАБЛИЦЫ ПО ЭТАПАМ")
    print("=" * 80)

    for k in range(1, n + 1):  # по предприятиям (этапам)
        print(f"\n--- Этап {k} (рассматриваем первые {k} предприятий) ---")

        for r in range(total_resources + 1):  # по доступным ресурсам
            print(f"\nРесурсы r = {r}:")
            best_income = 0
            best_x = 0
            best_prev_path = []

            for x in range(r + 1):  # по ресурсам для текущего предприятия
                # Доход от текущего предприятия при x ресурсах
                current_income = table[k - 1][x]
                # Максимальный доход от предыдущих k-1 предприятий при оставшихся ресурсах
                prev_income = dp[k - 1][r - x]
                total_income = prev_income + current_income

                print(
                    f"  x{k} = {x}: доход f{k}({x}) = {current_income} + "
                    f"доход от первых {k-1} предприятий с {r-x} ресурсами = {prev_income} → {total_income}"
                )

                if total_income > best_income:
                    best_income = total_income
                    best_x = x
                    best_prev_path = path[k - 1][r - x].copy()

            # Сохраняем лучший результат
            dp[k][r] = best_income
            path[k][r] = best_prev_path + [best_x]

            print(f"  ЛУЧШИЙ ВАРИАНТ: x{k} = {best_x}, общий доход = {best_income}")
            print(f"  Путь: {path[k][r]}")

        # Выводим текущее состояние таблицы
        print(f"\nТекущее состояние таблицы после этапа {k}:")
        current_dp = [row[:] for row in dp[: k + 1]]
        df_current = pd.DataFrame(current_dp)
        df_current.columns = [f"r={i}" for i in range(total_resources + 1)]
        df_current.index = [f"k={i}" for i in range(k + 1)]
        print(df_current)

    print("\n" + "=" * 80)
    print("ШАГ 3: НАХОЖДЕНИЕ ОПТИМАЛЬНОГО РЕШЕНИЯ")
    print("=" * 80)

    # Оптимальное решение - при распределении всех ресурсов на все предприятия
    optimal_distribution = path[n][total_resources]
    max_income = dp[n][total_resources]

    print(f"Максимальный доход достигается при распределении:")
    total_verified = 0
    for i, x in enumerate(optimal_distribution):
        income_i = table[i][x]
        print(f"  Предприятие {i+1}: {x} единиц ресурса → доход = {income_i}")
        total_verified += income_i

    print(f"\nСуммарный доход: {total_verified}")
    print(f"Оптимальное распределение: {optimal_distribution}")

    return optimal_distribution, max_income


def verify_solution(table, distribution):
    print("\n" + "=" * 80)
    print("ШАГ 4: ПРОВЕРКА РЕШЕНИЯ")
    print("=" * 80)

    total_income = 0
    print("Проверка распределения ресурсов:")
    for i, x in enumerate(distribution):
        income = table[i][x]
        total_income += income
        print(f"  Предприятие {i+1}: {x} ресурсов → f{i+1}({x}) = {income}")

    print(f"Общий доход: {total_income}")

    # Проверка использования всех ресурсов
    total_resources = sum(distribution)
    print(f"Использовано ресурсов: {total_resources}")

    return total_income


# Основная программа
print("ЗАДАЧА ОПТИМАЛЬНОГО РАСПРЕДЕЛЕНИЯ РЕСУРСОВ")
print("n=4 предприятия, s=6 единиц ресурса")

# Генерируем таблицу
table = generate_table()
print_table(table)

# Решаем задачу с пошаговым объяснением
optimal_dist, max_income = solve_step_by_step(table)

# Проверяем решение
verify_solution(table, optimal_dist)

# Дополнительная проверка условий
print("\n" + "=" * 80)
print("ПРОВЕРКА УСЛОВИЙ ТАБЛИЦЫ")
print("=" * 80)

# Проверка монотонного возрастания
print("Проверка монотонного возрастания:")
for i in range(len(table)):
    for j in range(1, len(table[0])):
        diff = table[i][j] - table[i][j - 1]
        if diff <= 0 or diff > 5:
            print(
                f"  Нарушение: предприятие {i+1}, переход от {j-1} к {j}: разность = {diff}"
            )
        else:
            print(f"  OK: предприятие {i+1}, переход от {j-1} к {j}: +{diff}")

# Проверка одинаковых значений в столбцах
print("\nПроверка одинаковых значений в столбцах (не более 2):")
for j in range(len(table[0])):
    column = [table[i][j] for i in range(len(table))]
    counts = {}
    for val in column:
        counts[val] = counts.get(val, 0) + 1

    violations = [val for val, count in counts.items() if count > 2]
    if violations:
        print(
            f"  Столбец {j}: НАРУШЕНИЕ - значения {violations} встречаются {counts[violations[0]]} раз"
        )
    else:
        print(f"  Столбец {j}: OK - все значения встречаются не более 2 раз")
