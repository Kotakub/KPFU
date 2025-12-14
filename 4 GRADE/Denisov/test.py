import matplotlib.pyplot as plt
import numpy as np


class FuzzyInferenceSystem:
    def __init__(self):
        self.rules = []
        self.variables = {}

    def load_kb(self, filename="P:/KPFU/4 GRADE/Denisov/kb.txt"):
        """Загрузка правил из файла kb.txt"""
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    parts = line.split("=>")
                    if len(parts) == 2:
                        left = parts[0].strip().split()
                        right = parts[1].strip().split()
                        self.rules.append(
                            {
                                "input_var": left[0],
                                "input_val": left[1],
                                "output_var": right[0],
                                "output_val": right[1],
                            }
                        )

    def load_vars(self, filename="P:/KPFU/4 GRADE/Denisov/vars.txt"):
        """Загрузка переменных из файла vars.txt"""
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    parts = line.split()
                    var_name = parts[0]
                    var_value = float(parts[1])

                    membership_functions = []
                    for i in range(3):
                        base_idx = 2 + i * 4
                        val_name = parts[base_idx]
                        start = float(parts[base_idx + 1])
                        middle = float(parts[base_idx + 2])
                        end = float(parts[base_idx + 3])

                        membership_functions.append(
                            {
                                "name": val_name,
                                "start": start,
                                "middle": middle,
                                "end": end,
                            }
                        )

                    self.variables[var_name] = {
                        "value": var_value,
                        "functions": membership_functions,
                    }

    def triangular_mf(self, x, start, middle, end):
        """Треугольная/трапециевидная функция принадлежности"""
        if middle == start:  # Левый угол срезан
            if x <= start:
                return 1.0
            elif x >= end:
                return 0.0
            else:  # start < x < end
                return (end - x) / (end - start)

        if middle == end:  # Правый угол срезан
            if x <= start:
                return 0.0
            elif x >= end:
                return 1.0
            else:
                return (x - start) / (end - start)

        if x <= start or x >= end:
            return 0.0
        elif start < x <= middle:
            return (x - start) / (middle - start)
        else:
            return (end - x) / (end - middle)

    def fuzzify(self):
        """Фаззификация: вычисление степеней принадлежности для входных переменных"""
        fuzzified = {}
        for var_name, var_data in self.variables.items():
            if var_data["value"] != 0:  # входная переменная
                x = var_data["value"]
                for func in var_data["functions"]:
                    membership = self.triangular_mf(
                        x, func["start"], func["middle"], func["end"]
                    )
                    fuzzified[(var_name, func["name"])] = membership
        return fuzzified

    def apply_rules(self, fuzzified):
        """Применение правил: активация выходных функций"""
        activated = {}
        for rule in self.rules:
            key = (rule["input_var"], rule["input_val"])
            if key in fuzzified:
                alpha = fuzzified[key]
                if alpha > 0:  # ← Игнорируем нулевые активации!
                    output_key = (rule["output_var"], rule["output_val"])
                    if output_key in activated:
                        activated[output_key] = max(activated[output_key], alpha)
                    else:
                        activated[output_key] = alpha
        return activated

    def aggregate(self, activated):
        """Агрегация: построение результирующей функции принадлежности"""
        output_var = None
        for (var_name, _), _ in activated.items():
            output_var = var_name
            break

        if output_var is None:
            return None, None

        functions = self.variables[output_var]["functions"]
        x_min = min(f["start"] for f in functions)
        x_max = max(f["end"] for f in functions)
        x_vals = np.linspace(x_min, x_max, 1000)
        y_vals = np.zeros_like(x_vals)

        print(f"\n=== ОТЛАДКА АГРЕГАЦИИ ===")
        print(f"Активированные: {activated}")

        for (_, val_name), alpha in activated.items():
            print(f"\nТерм: {val_name}, alpha={alpha}")
            for func in functions:
                if func["name"] == val_name:
                    print(f"  Функция: {func['start']}-{func['middle']}-{func['end']}")

                    # ОТЛАДКА: проверяем ключевые точки
                    test_x = [400, 800, 1200, 1300]
                    for tx in test_x:
                        y_raw = self.triangular_mf(
                            tx, func["start"], func["middle"], func["end"]
                        )
                        y_clipped = min(y_raw, alpha)
                        print(f"    x={tx}: y_raw={y_raw:.3f}, clipped={y_clipped:.3f}")

                    # ОСНОВНОЙ КОД: заполняем y_vals для ВСЕХ x
                    for i, x in enumerate(x_vals):
                        y = self.triangular_mf(
                            x, func["start"], func["middle"], func["end"]
                        )
                        y_clipped = min(y, alpha)
                        y_vals[i] = max(y_vals[i], y_clipped)

        return x_vals, y_vals

    def defuzzify_centroid(self, x_vals, y_vals):
        """Дефаззификация методом центра тяжести"""
        if np.sum(y_vals) == 0:
            return 0.0
        return np.sum(x_vals * y_vals) / np.sum(y_vals)

    def run(self):
        """Запуск нечёткого вывода"""
        # 1. Фаззификация
        fuzzified = self.fuzzify()
        print("Фаззификация:", fuzzified)

        # 2. Применение правил
        activated = self.apply_rules(fuzzified)
        print("Активированные правила:", activated)

        # 3. Агрегация
        x_vals, y_vals = self.aggregate(activated)
        if x_vals is None:
            print("Нет активированных правил")
            return 0.0

        # 4. Дефаззификация
        centroid = self.defuzzify_centroid(x_vals, y_vals)
        print(f"Центр тяжести (выходное значение): {centroid:.2f}")

        # Визуализация
        self.plot_result(x_vals, y_vals, centroid)
        return centroid

    def plot_result(self, x_vals, y_vals, centroid):
        """Визуализация результирующей функции принадлежности"""
        plt.figure(figsize=(10, 6))
        plt.plot(x_vals, y_vals, "b-", linewidth=2, label="Агрегированная функция")
        plt.fill_between(x_vals, 0, y_vals, alpha=0.3)
        plt.axvline(
            x=centroid,
            color="r",
            linestyle="--",
            label=f"Центр тяжести = {centroid:.2f}",
        )
        plt.xlabel("x")
        plt.ylabel("Степень принадлежности")
        plt.title("Результат нечёткого вывода")
        plt.legend()
        plt.grid(True)
        plt.show()


# Основная программа
if __name__ == "__main__":
    fis = FuzzyInferenceSystem()

    fis.load_kb()
    fis.load_vars()

    result = fis.run()

    print(f"\nИтоговое выходное значение: {result:.2f}")
