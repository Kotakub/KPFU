import tkinter as tk
from tkinter import ttk, messagebox


class DepositCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Депозитный калькулятор")
        self.root.geometry("400x400")
        self.root.resizable(False, False)

        self.create_widgets()

    def create_widgets(self):
        # Фрейм для ввода данных
        input_frame = ttk.LabelFrame(self.root, text="Параметры вклада", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Сумма вклада
        ttk.Label(input_frame, text="Сумма вклада:").grid(
            row=0, column=0, sticky="w", pady=2
        )
        self.amount_entry = ttk.Entry(input_frame)
        self.amount_entry.grid(row=0, column=1, sticky="ew", pady=2, padx=(5, 0))

        # Процентная ставка
        ttk.Label(input_frame, text="Процентная ставка (% годовых):").grid(
            row=1, column=0, sticky="w", pady=2
        )
        self.rate_entry = ttk.Entry(input_frame)
        self.rate_entry.grid(row=1, column=1, sticky="ew", pady=2, padx=(5, 0))

        # Срок вклада
        ttk.Label(input_frame, text="Срок вклада:").grid(
            row=2, column=0, sticky="w", pady=2
        )
        self.term_entry = ttk.Entry(input_frame)
        self.term_entry.grid(row=2, column=1, sticky="ew", pady=2, padx=(5, 0))

        # Выбор единиц срока
        self.term_unit = tk.StringVar(value="years")
        ttk.Radiobutton(
            input_frame, text="Месяцы", variable=self.term_unit, value="months"
        ).grid(row=3, column=0, sticky="w", pady=2)
        ttk.Radiobutton(
            input_frame, text="Годы", variable=self.term_unit, value="years"
        ).grid(row=3, column=1, sticky="w", pady=2)

        # Кнопка расчета
        ttk.Button(input_frame, text="Рассчитать", command=self.calculate_deposit).grid(
            row=4, column=0, columnspan=2, pady=10
        )

        # Фрейм для результатов
        self.result_frame = ttk.LabelFrame(
            self.root, text="Результаты расчета", padding=10
        )
        self.result_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Итоговая сумма
        ttk.Label(self.result_frame, text="Итоговая сумма:").grid(
            row=0, column=0, sticky="w", pady=5
        )
        self.final_amount_label = ttk.Label(
            self.result_frame, text="0.00 ₽", font=("TkDefaultFont", 10, "bold")
        )
        self.final_amount_label.grid(row=0, column=1, sticky="w", pady=5)

        # Прибыль
        # ttk.Label(self.result_frame, text="Прибыль:").grid(
        #     row=1, column=0, sticky="w", pady=5
        # )
        # self.profit_label = ttk.Label(
        #     self.result_frame, text="0.00 ₽", font=("TkDefaultFont", 10, "bold")
        # )
        # self.profit_label.grid(row=1, column=1, sticky="w", pady=5)

        # Проценты
        ttk.Label(self.result_frame, text="Начисленные проценты:").grid(
            row=2, column=0, sticky="w", pady=5
        )
        self.interest_label = ttk.Label(
            self.result_frame, text="0.00 ₽", font=("TkDefaultFont", 10, "bold")
        )
        self.interest_label.grid(row=2, column=1, sticky="w", pady=5)

        # Настройка весов колонок для растягивания
        input_frame.columnconfigure(1, weight=1)
        self.result_frame.columnconfigure(1, weight=1)

    def calculate_deposit(self):
        try:
            # Получаем данные из полей ввода
            initial_amount = float(self.amount_entry.get())
            annual_rate = float(self.rate_entry.get())
            term = float(self.term_entry.get())
            period = self.term_unit.get()

            # Проверка на положительные значения
            if initial_amount <= 0 or annual_rate <= 0 or term <= 0:
                messagebox.showerror(
                    "Ошибка", "Все значения должны быть положительными"
                )
                return

            # Преобразуем срок в годы для расчета
            if period == "months":
                term_years = term / 12
            else:
                term_years = term

            rate_decimal = annual_rate / 100
            final_amount = initial_amount * (1 + rate_decimal) ** term_years

            # Округляем до 2 знаков после запятой
            interest = round(final_amount - initial_amount, 2)
            final_amount = round(final_amount, 2)

            # Обновляем результаты
            self.final_amount_label.config(
                text=f"{final_amount:,.2f} ₽".replace(",", " ")
            )
            # self.profit_label.config(text=f"{interest:,.2f} ₽".replace(",", " "))
            self.interest_label.config(text=f"{interest:,.2f} ₽".replace(",", " "))

        except ValueError:
            messagebox.showerror(
                "Ошибка", "Пожалуйста, введите корректные числовые значения"
            )
        except Exception as e:
            messagebox.showerror("Ошибка", f"Произошла ошибка: {str(e)}")


def main():
    root = tk.Tk()
    app = DepositCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
