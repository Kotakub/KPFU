import numpy as np


def get_discount_factor(i):
    """Вычисление коэффициента дисконтирования"""
    return 1 - 0.842 * (i / (5 * (i + 1)))


def solve_gardener_recursive_method(i, stages=3):
    """
    Решение задачи садовника рекурсивным методом

    Parameters:
    i - номер студента в списке группы
    stages - количество этапов
    """
    print("=" * 80)
    print("РЕШЕНИЕ ЗАДАЧИ САДОВНИКА РЕКУРСИВНЫМ МЕТОДОМ")
    print("=" * 80)

    # Матрицы переходных вероятностей
    P1 = np.array([[0.2, 0.5, 0.3], [0.0, 0.5, 0.5], [0.0, 0.0, 1.0]])

    P2 = np.array([[0.3, 0.6, 0.1], [0.1, 0.6, 0.3], [0.05, 0.4, 0.55]])

    # Матрицы доходов
    A1 = np.array([[7, 6, 3], [0, 5, 1], [0, 0, -1]])

    A2 = np.array([[6, 5, -1], [7, 4, 0], [6, 3, -2]])

    # Коэффициент дисконтирования
    y = get_discount_factor(i)
    print(f"\nНомер студента: i = {i}")
    print(f"Коэффициент дисконтирования: y = {y:.6f}")

    states = ["Хорошее (1)", "Удовлетворительное (2)", "Плохое (3)"]
    n_states = 3

    # Таблица значений V_t(s) для каждого этапа
    V = np.zeros((stages + 1, n_states))  # +1 для этапа 0 (конечного)
    policy = np.zeros((stages, n_states), dtype=int)

    print("\n" + "=" * 80)
    print("РАСЧЕТ ПО ЭТАПАМ (ОБРАТНЫЙ ХОД)")
    print("=" * 80)

    # Начальные условия: V_4(s) = 0 для всех s
    print(f"\nЭтап 4 (последний): V_4(1) = V_4(2) = V_4(3) = 0")

    # Обратный проход от этапа 3 к этапу 1
    for t in range(stages - 1, -1, -1):
        print(f"\n" + "-" * 80)
        print(f"РАСЧЕТ ДЛЯ ЭТАПА {t+1}")
        print(f"(используем значения V_{t+2} с предыдущего этапа)")
        print("-" * 80)

        # Показываем текущие значения V_{t+2}
        print(f"\nЗначения V_{t+2}:")
        print(f"V_{t+2}(1) = {V[t+1, 0]:.6f}")
        print(f"V_{t+2}(2) = {V[t+1, 1]:.6f}")
        print(f"V_{t+2}(3) = {V[t+1, 2]:.6f}")

        print(f"\nДля каждого состояния s вычисляем:")
        print(f"V_{t+1}(s) = max[ R_k(s) + y * Σ_j P_k(s,j) * V_{t+2}(j) ]")
        print(f"где k ∈ {{1, 2}} - номер действия, y = {y:.6f}")
        print(f"\nЗдесь R_k(s) = Σ_j P_k(s,j) * A_k(s,j)")

        # Вычисляем R-значения для каждого состояния и действия
        print(f"\n" + "=" * 60)
        print(f"ВЫЧИСЛЕНИЕ R-ЗНАЧЕНИЙ ДЛЯ ЭТАПА {t+1}")
        print("=" * 60)

        # R1 значения (действие 1)
        print(f"\nR-значения для действия 1 (не вносить удобрения):")
        R1 = np.zeros(n_states)
        for s in range(n_states):
            R1[s] = np.sum(P1[s] * A1[s])
            print(f"R₁({s+1}) = Σ_j P₁({s+1},j) * A₁({s+1},j) = {R1[s]:.6f}")

            # Подробный расчет
            print(f"  Детально: ", end="")
            terms = []
            for j in range(n_states):
                if P1[s, j] > 0:
                    terms.append(f"{P1[s, j]:.2f}*{A1[s, j]}")
            print(" + ".join(terms) + f" = {R1[s]:.6f}")

        # R2 значения (действие 2)
        print(f"\nR-значения для действия 2 (вносить удобрения):")
        R2 = np.zeros(n_states)
        for s in range(n_states):
            R2[s] = np.sum(P2[s] * A2[s])
            print(f"R₂({s+1}) = Σ_j P₂({s+1},j) * A₂({s+1},j) = {R2[s]:.6f}")

            # Подробный расчет
            print(f"  Детально: ", end="")
            terms = []
            for j in range(n_states):
                if P2[s, j] > 0:
                    terms.append(f"{P2[s, j]:.2f}*{A2[s, j]}")
            print(" + ".join(terms) + f" = {R2[s]:.6f}")

        print(f"\n" + "=" * 60)
        print(f"РАСЧЕТ V_{t+1}(s) С УЧЕТОМ БУДУЩИХ ВЫИГРЫШЕЙ")
        print("=" * 60)

        for s in range(n_states):
            print(f"\n--- Состояние {s+1} ({states[s]}) ---")

            # Для действия 1
            future_value1 = 0
            print(f"\nДействие 1 (не вносить удобрения):")
            print(f"R₁({s+1}) = {R1[s]:.6f}")
            print(f"Будущая компонента: y * Σ_j P₁({s+1},j) * V_{t+2}(j)")
            print(f"  = {y:.6f} * [", end="")

            terms1 = []
            for j in range(n_states):
                if P1[s, j] > 0:
                    term = P1[s, j] * V[t + 1, j]
                    future_value1 += term
                    terms1.append(f"{P1[s, j]:.2f}*{V[t+1, j]:.6f}")

            print(" + ".join(terms1) + "]")
            future_value1 *= y
            print(f"  = {y:.6f} * {future_value1/y:.6f} = {future_value1:.6f}")

            total1 = R1[s] + future_value1
            print(
                f"Итого V_{t+1}⁽¹⁾({s+1}) = {R1[s]:.6f} + {future_value1:.6f} = {total1:.6f}"
            )

            # Для действия 2
            future_value2 = 0
            print(f"\nДействие 2 (вносить удобрения):")
            print(f"R₂({s+1}) = {R2[s]:.6f}")
            print(f"Будущая компонента: y * Σ_j P₂({s+1},j) * V_{t+2}(j)")
            print(f"  = {y:.6f} * [", end="")

            terms2 = []
            for j in range(n_states):
                if P2[s, j] > 0:
                    term = P2[s, j] * V[t + 1, j]
                    future_value2 += term
                    terms2.append(f"{P2[s, j]:.2f}*{V[t+1, j]:.6f}")

            print(" + ".join(terms2) + "]")
            future_value2 *= y
            print(f"  = {y:.6f} * {future_value2/y:.6f} = {future_value2:.6f}")

            total2 = R2[s] + future_value2
            print(
                f"Итого V_{t+1}⁽²⁾({s+1}) = {R2[s]:.6f} + {future_value2:.6f} = {total2:.6f}"
            )

            # Выбор оптимального действия
            if total1 >= total2:
                V[t, s] = total1
                policy[t, s] = 1
                print(
                    f"\nОптимально: V_{t+1}({s+1}) = max({total1:.6f}, {total2:.6f}) = {total1:.6f}"
                )
                print(f"Выбираем действие 1 (не вносить удобрения)")
            else:
                V[t, s] = total2
                policy[t, s] = 2
                print(
                    f"\nОптимально: V_{t+1}({s+1}) = max({total1:.6f}, {total2:.6f}) = {total2:.6f}"
                )
                print(f"Выбираем действие 2 (вносить удобрения)")

    # ВЫВОД РЕЗУЛЬТАТОВ
    print("\n" + "=" * 80)
    print("ИТОГОВЫЕ РЕЗУЛЬТАТЫ")
    print("=" * 80)

    # Таблица значений V_t(s)
    print(f"\nТАБЛИЦА ЗНАЧЕНИЙ V_t(s):")
    print(f"{'Этап':<6} {'V_t(1)':<15} {'V_t(2)':<15} {'V_t(3)':<15}")
    print("-" * 53)
    for t_idx in range(stages + 1):
        if t_idx == 0:
            print(f"{'t=4':<6} {'0.000000':<15} {'0.000000':<15} {'0.000000':<15}")
        else:
            t = t_idx - 1
            print(
                f"{f't={t_idx}':<6} {V[t, 0]:<15.6f} {V[t, 1]:<15.6f} {V[t, 2]:<15.6f}"
            )

    # Таблица оптимальных политик
    print(f"\nТАБЛИЦА ОПТИМАЛЬНЫХ ПОЛИТИК:")
    print(f"{'Этап':<6} {'Состояние 1':<25} {'Состояние 2':<25} {'Состояние 3':<25}")
    print("-" * 85)
    for t in range(stages):
        policy_str = []
        for s in range(n_states):
            if policy[t, s] == 1:
                policy_str.append("1 (не вносить удобрения)")
            else:
                policy_str.append("2 (вносить удобрения)")
        print(
            f"{f't={t+1}':<6} {policy_str[0]:<25} {policy_str[1]:<25} {policy_str[2]:<25}"
        )

    # ПОДРОБНЫЙ РАСЧЕТ ПЕРВОГО ЭТАПА (как в примере)
    print("\n" + "=" * 80)
    print("ПОДРОБНЫЙ РАСЧЕТ ДЛЯ НАЧАЛЬНОГО ЭТАПА (t=1)")
    print("=" * 80)

    print(f"\nДля этапа 1 используем значения V_2:")
    print(f"V_2(1) = {V[1, 0]:.6f}, V_2(2) = {V[1, 1]:.6f}, V_2(3) = {V[1, 2]:.6f}")
    print(f"Коэффициент дисконтирования y = {y:.6f}")

    # Пересчитываем R-значения для этапа 1
    R1_stage1 = [np.sum(P1[s] * A1[s]) for s in range(n_states)]
    R2_stage1 = [np.sum(P2[s] * A2[s]) for s in range(n_states)]

    print(f"\nR-значения для этапа 1:")
    print(
        f"Действие 1: R₁(1) = {R1_stage1[0]:.6f}, R₁(2) = {R1_stage1[1]:.6f}, R₁(3) = {R1_stage1[2]:.6f}"
    )
    print(
        f"Действие 2: R₂(1) = {R2_stage1[0]:.6f}, R₂(2) = {R2_stage1[1]:.6f}, R₂(3) = {R2_stage1[2]:.6f}"
    )

    # Расчет для каждого начального состояния
    print(f"\n" + "-" * 80)
    print("РАСЧЕТ ДЛЯ КАЖДОГО НАЧАЛЬНОГО СОСТОЯНИЯ:")
    print("-" * 80)

    for s in range(n_states):
        print(f"\nНачальное состояние: {states[s]}")

        # Будущая компонента для действия 1
        future1 = 0
        future1_terms = []
        for j in range(n_states):
            if P1[s, j] > 0:
                term = P1[s, j] * V[1, j]
                future1 += term
                future1_terms.append(f"{P1[s, j]:.2f}*{V[1, j]:.6f}")

        future1_discounted = y * future1

        # Будущая компонента для действия 2
        future2 = 0
        future2_terms = []
        for j in range(n_states):
            if P2[s, j] > 0:
                term = P2[s, j] * V[1, j]
                future2 += term
                future2_terms.append(f"{P2[s, j]:.2f}*{V[1, j]:.6f}")

        future2_discounted = y * future2

        print(f"\nДействие 1:")
        print(f"  V₁⁽¹⁾({s+1}) = R₁({s+1}) + y * Σ_j P₁({s+1},j) * V₂(j)")
        print(
            f"            = {R1_stage1[s]:.6f} + {y:.6f} * ({' + '.join(future1_terms)})"
        )
        print(f"            = {R1_stage1[s]:.6f} + {y:.6f} * {future1:.6f}")
        print(f"            = {R1_stage1[s]:.6f} + {future1_discounted:.6f}")
        print(f"            = {R1_stage1[s] + future1_discounted:.6f}")

        print(f"\nДействие 2:")
        print(f"  V₁⁽²⁾({s+1}) = R₂({s+1}) + y * Σ_j P₂({s+1},j) * V₂(j)")
        print(
            f"            = {R2_stage1[s]:.6f} + {y:.6f} * ({' + '.join(future2_terms)})"
        )
        print(f"            = {R2_stage1[s]:.6f} + {y:.6f} * {future2:.6f}")
        print(f"            = {R2_stage1[s]:.6f} + {future2_discounted:.6f}")
        print(f"            = {R2_stage1[s] + future2_discounted:.6f}")

        # Оптимальное решение
        total1 = R1_stage1[s] + future1_discounted
        total2 = R2_stage1[s] + future2_discounted

        if total1 >= total2:
            print(
                f"\nОптимально: V₁({s+1}) = max({total1:.6f}, {total2:.6f}) = {total1:.6f}"
            )
            print(f"Действие: 1 (не вносить удобрения)")
        else:
            print(
                f"\nОптимально: V₁({s+1}) = max({total1:.6f}, {total2:.6f}) = {total2:.6f}"
            )
            print(f"Действие: 2 (вносить удобрения)")

    return V, policy


def main():
    """Основная функция программы"""
    print("=" * 80)
    print("РЕШЕНИЕ ЗАДАЧИ САДОВНИКА")
    print("(рекурсивный метод с подстановкой значений)")
    print("=" * 80)

    # Запрос номера студента
    i = int(input("\nВведите номер студента i: "))

    # Решение задачи
    V, policy = solve_gardener_recursive_method(i, stages=3)

    # Сводка
    print("\n" + "=" * 80)
    print("СВОДКА")
    print("=" * 80)

    states = ["Хорошее (1)", "Удовлетворительное (2)", "Плохое (3)"]

    print(f"\nДля номера студента i = {i}:")
    print(f"Коэффициент дисконтирования y = {get_discount_factor(i):.6f}")

    print(f"\nОптимальные значения для первого этапа:")
    for s in range(3):
        action = "не вносить удобрения" if policy[0, s] == 1 else "вносить удобрения"
        print(f"  {states[s]}: V₁({s+1}) = {V[0, s]:.6f}, действие: {action}")


if __name__ == "__main__":
    main()
