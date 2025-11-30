import random


def generate_table():
    # Генерируем таблицу как на фото
    table = [
        [0, 5, 9, 11, 15, 16, 20],  # f1
        [0, 4, 5, 6, 11, 14, 16],  # f2
        [0, 4, 5, 9, 12, 14, 19],  # f3
        [0, 3, 4, 8, 13, 15, 20],  # f4
    ]
    return table


def print_main_table(table):
    print("ОСНОВНАЯ ТАБЛИЦА ДОХОДОВ")
    print("=" * 50)
    headers = ["xᵢ"] + [f"{i}" for i in range(7)]
    print("| {:3} |".format(headers[0]), end="")
    for header in headers[1:]:
        print(" {:^3} |".format(header), end="")
    print()
    print("-" * 53)

    names = ["f₁", "f₂", "f₃", "f₄"]
    for i, row in enumerate(table):
        print("| {:3} |".format(names[i]), end="")
        for val in row:
            print(" {:^3} |".format(val), end="")
        print()


def solve_dynamic_programming(table):
    print("\n" + "=" * 60)
    print("ШАГ 1: РАСПРЕДЕЛЕНИЕ МЕЖДУ 3-м И 4-м ПРЕДПРИЯТИЯМИ")
    print("=" * 60)

    # Таблица для f3 + f4
    f3_f4 = [[0] * 7 for _ in range(7)]
    optimal_x3 = [[0] * 7 for _ in range(7)]

    print("Таблица f₃ + f₄:")
    print("x₃\\S |", " | ".join(f"{s:2}" for s in range(7)))
    print("-" * 45)

    for x3 in range(7):  # ресурсы для 3-го предприятия
        row = []
        for total_s in range(7):  # общие ресурсы для 3 и 4 предприятий
            if x3 <= total_s:
                x4 = total_s - x3  # ресурсы для 4-го предприятия
                if x4 < 7:  # проверка границ
                    income = table[2][x3] + table[3][x4]
                    f3_f4[x3][total_s] = income
                    row.append(f"{income:2}")
                else:
                    f3_f4[x3][total_s] = 0
                    row.append(" 0")
            else:
                f3_f4[x3][total_s] = 0
                row.append(" 0")
        print(f" {x3:2}  |", " | ".join(row))

    # Находим оптимальные значения для каждого total_s
    print("\nОптимальные значения f₃ + f₄:")
    print("S | max(f₃+f₄) | x₃*")
    print("-" * 20)

    optimal_f3_f4 = [0] * 7
    optimal_x3_values = [0] * 7

    for total_s in range(7):
        max_income = 0
        best_x3 = 0
        for x3 in range(total_s + 1):
            if f3_f4[x3][total_s] > max_income:
                max_income = f3_f4[x3][total_s]
                best_x3 = x3
        optimal_f3_f4[total_s] = max_income
        optimal_x3_values[total_s] = best_x3
        print(f"{total_s} |     {max_income:2}     | {best_x3:2}")

    print("\n" + "=" * 60)
    print("ШАГ 2: РАСПРЕДЕЛЕНИЕ МЕЖДУ 2-м И (3,4) ПРЕДПРИЯТИЯМИ")
    print("=" * 60)

    # Таблица для f2 + (f3+f4)
    f2_combined = [[0] * 7 for _ in range(7)]
    optimal_x2 = [[0] * 7 for _ in range(7)]

    print("Таблица f₂ + max(f₃+f₄):")
    print("x₂\\S |", " | ".join(f"{s:2}" for s in range(7)))
    print("-" * 45)

    for x2 in range(7):  # ресурсы для 2-го предприятия
        row = []
        for total_s in range(7):  # общие ресурсы
            if x2 <= total_s:
                remaining_s = total_s - x2  # ресурсы для предприятий 3 и 4
                income = table[1][x2] + optimal_f3_f4[remaining_s]
                f2_combined[x2][total_s] = income
                optimal_x2[x2][total_s] = optimal_x3_values[remaining_s]
                row.append(f"{income:2}")
            else:
                f2_combined[x2][total_s] = 0
                row.append(" 0")
        print(f" {x2:2}  |", " | ".join(row))

    # Находим оптимальные значения
    print("\nОптимальные значения f₂ + max(f₃+f₄):")
    print("S | max доход | x₂* | x₃*")
    print("-" * 25)

    optimal_f2_combined = [0] * 7
    optimal_x2_values = [0] * 7
    optimal_x3_final = [0] * 7

    for total_s in range(7):
        max_income = 0
        best_x2 = 0
        best_x3 = 0
        for x2 in range(total_s + 1):
            if f2_combined[x2][total_s] > max_income:
                max_income = f2_combined[x2][total_s]
                best_x2 = x2
                remaining = total_s - x2
                best_x3 = optimal_x3_values[remaining]
        optimal_f2_combined[total_s] = max_income
        optimal_x2_values[total_s] = best_x2
        optimal_x3_final[total_s] = best_x3
        x4 = total_s - best_x2 - best_x3
        print(f"{total_s} |    {max_income:2}    | {best_x2:2}  | {best_x3:2}")

    print("\n" + "=" * 60)
    print("ШАГ 3: ФИНАЛЬНОЕ РАСПРЕДЕЛЕНИЕ (ВСЕ 4 ПРЕДПРИЯТИЯ)")
    print("=" * 60)

    # Финальное распределение для всех 6 ресурсов
    total_resources = 6

    print("Распределение 6 ресурсов между 4 предприятиями:")
    print("x₁\\S |", " | ".join(f"{s:2}" for s in range(7)))
    print("-" * 45)

    best_income = 0
    best_distribution = []

    for x1 in range(7):  # ресурсы для 1-го предприятия
        if x1 <= total_resources:
            remaining = total_resources - x1
            income = table[0][x1] + optimal_f2_combined[remaining]
            row = []
            for s in range(7):
                if x1 <= s:
                    rem = s - x1
                    row.append(f"{table[0][x1] + optimal_f2_combined[rem]:2}")
                else:
                    row.append(" 0")
            print(f" {x1:2}  |", " | ".join(row))

            if income > best_income:
                best_income = income
                x2 = optimal_x2_values[remaining]
                x3 = optimal_x3_final[remaining]
                x4 = remaining - x2 - x3
                best_distribution = [x1, x2, x3, x4]
        else:
            row = [" 0"] * 7
            print(f" {x1:2}  |", " | ".join(row))

    print(f"\nОПТИМАЛЬНОЕ РЕШЕНИЕ:")
    print(f"Максимальный доход: F(x*) = {best_income}")
    print(f"Распределение ресурсов:")
    print(
        f"  x₁* = {best_distribution[0]} → f₁({best_distribution[0]}) = {table[0][best_distribution[0]]}"
    )
    print(
        f"  x₂* = {best_distribution[1]} → f₂({best_distribution[1]}) = {table[1][best_distribution[1]]}"
    )
    print(
        f"  x₃* = {best_distribution[2]} → f₃({best_distribution[2]}) = {table[2][best_distribution[2]]}"
    )
    print(
        f"  x₄* = {best_distribution[3]} → f₄({best_distribution[3]}) = {table[3][best_distribution[3]]}"
    )

    # Проверка
    total_check = sum(best_distribution)
    income_check = (
        table[0][best_distribution[0]]
        + table[1][best_distribution[1]]
        + table[2][best_distribution[2]]
        + table[3][best_distribution[3]]
    )

    print(f"\nПроверка:")
    print(f"Сумма ресурсов: {total_check}/6")
    print(f"Сумма доходов: {income_check}")

    return best_distribution, best_income


# Запуск программы
table = generate_table()
print_main_table(table)

distribution, max_income = solve_dynamic_programming(table)
