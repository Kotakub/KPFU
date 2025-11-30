import tkinter as tk
from tkinter import ttk, messagebox
import math
from decimal import Decimal, getcontext

# Установка точности до 4 знаков после запятой
getcontext().prec = 8  # общая точность (4 до + 4 после запятой для 1,000,000)
getcontext().rounding = "ROUND_HALF_UP"


class CreditCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Кредитный калькулятор")
        self.root.geometry("800x600")

        # Основные переменные
        self.create_widgets()

    def create_widgets(self):
        # Фрейм для ввода данных
        input_frame = ttk.LabelFrame(self.root, text="Параметры кредита", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        # Сумма кредита
        ttk.Label(input_frame, text="Сумма кредита:").grid(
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

        # Срок кредита
        ttk.Label(input_frame, text="Срок кредита:").grid(
            row=2, column=0, sticky="w", pady=2
        )
        self.term_entry = ttk.Entry(input_frame)
        self.term_entry.grid(row=2, column=1, sticky="ew", pady=2, padx=(5, 0))

        # Выбор единиц срока
        self.term_unit = tk.StringVar(value="months")
        ttk.Radiobutton(
            input_frame, text="Месяцы", variable=self.term_unit, value="months"
        ).grid(row=3, column=0, sticky="w", pady=2)
        ttk.Radiobutton(
            input_frame, text="Годы", variable=self.term_unit, value="years"
        ).grid(row=3, column=1, sticky="w", pady=2)

        # Тип кредита
        ttk.Label(input_frame, text="Тип кредита:").grid(
            row=4, column=0, sticky="w", pady=2
        )
        self.loan_type = tk.StringVar(value="Аннуитетный")
        ttk.Combobox(
            input_frame,
            textvariable=self.loan_type,
            values=["Аннуитетный", "Дифференцированный"],
            state="readonly",
        ).grid(row=4, column=1, sticky="ew", pady=2, padx=(5, 0))

        # Кнопка расчета
        ttk.Button(input_frame, text="Рассчитать", command=self.calculate).grid(
            row=5, column=0, columnspan=2, pady=10
        )

        # Фрейм для результатов
        self.result_frame = ttk.LabelFrame(
            self.root, text="Результаты расчета", padding=10
        )
        self.result_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Настройка веса колонок для растягивания
        input_frame.columnconfigure(1, weight=1)

    def validate_input(self):
        """Проверка корректности введенных данных с конкретными сообщениями об ошибках"""
        errors = []

        # Проверка суммы кредита
        amount_text = self.amount_entry.get().strip()
        if not amount_text:
            errors.append("Поле 'Сумма кредита' не заполнено")
        else:
            try:
                amount = float(amount_text)
                if amount <= 0:
                    errors.append(
                        "Сумма кредита должна быть положительным числом и с точкой, вместо запятой"
                    )
            except ValueError:
                errors.append(
                    "Сумма кредита должна быть числом и с точкой, вместо запятой"
                )

        # Проверка процентной ставки
        rate_text = self.rate_entry.get().strip()
        if not rate_text:
            errors.append("Поле 'Процентная ставка' не заполнено")
        else:
            try:
                rate = float(rate_text)
                if rate <= 0:
                    errors.append(
                        "Процентная ставка должна быть положительным числом и с точкой, вместо запятой"
                    )
                if rate > 100:  # Разумное ограничение
                    errors.append("Процентная ставка слишком высока")
            except ValueError:
                errors.append(
                    "Процентная ставка должна быть числом и с точкой, вместо запятой"
                )

        # Проверка срока кредита
        term_text = self.term_entry.get().strip()
        if not term_text:
            errors.append("Поле 'Срок кредита' не заполнено")
        else:
            try:
                term = int(term_text)
                if term <= 0:
                    errors.append("Срок кредита должен быть положительным целым числом")

                term_unit = self.term_unit.get()
                if term_unit == "years" and term > 50:
                    errors.append("Срок кредита не может превышать 50 лет")
                elif term_unit == "months" and term > 600:
                    errors.append("Срок кредита не может превышать 600 месяцев")

            except ValueError:
                errors.append("Срок кредита должен быть целым числом")

        return errors

    def calculate(self):
        # Проверка корректности данных
        errors = self.validate_input()
        if errors:
            error_message = "Обнаружены ошибки в введенных данных:\n\n" + "\n".join(
                f"• {error}" for error in errors
            )
            messagebox.showerror("Ошибка ввода данных", error_message)
            return

        try:
            # Получение данных из полей ввода
            amount = float(self.amount_entry.get())
            rate = float(self.rate_entry.get())
            term = float(self.term_entry.get())
            term_unit = self.term_unit.get()
            loan_type = self.loan_type.get()

            # Конвертация срока в месяцы
            if term_unit == "years":
                term_months = int(term * 12)
            else:
                term_months = int(term)

            # Расчет в зависимости от типа кредита
            if loan_type == "Аннуитетный":
                self.calculate_annuity(amount, rate, term_months)
            else:
                self.calculate_differentiated(amount, rate, term_months)

        except Exception as e:
            messagebox.showerror(
                "Ошибка расчета", f"Произошла ошибка при расчете: {str(e)}"
            )

    def calculate_annuity(self, amount, annual_rate, term_months):
        # Очистка предыдущих результатов
        for widget in self.result_frame.winfo_children():
            widget.destroy()

        # Месячная процентная ставка
        monthly_rate = annual_rate / 12 / 100

        # Расчет аннуитетного платежа
        if monthly_rate == 0:
            monthly_payment = amount / term_months
        else:
            monthly_payment = (
                amount
                * monthly_rate
                * (1 + monthly_rate) ** term_months
                / ((1 + monthly_rate) ** term_months - 1)
            )

        monthly_payment = round(monthly_payment, 2)
        total_payment = monthly_payment * (term_months - 1)

        # Расчет остатка долга перед последним платежом
        remaining_debt = amount
        for month in range(1, term_months):
            interest_payment = round(remaining_debt * monthly_rate, 2)
            principal_payment = round(monthly_payment - interest_payment, 2)
            remaining_debt -= principal_payment

        # Последний платеж с корректировкой
        last_interest = round(remaining_debt * monthly_rate, 2)
        last_payment = remaining_debt + last_interest
        last_payment = round(last_payment, 2)

        total_payment += last_payment
        overpayment = total_payment - amount

        # Вывод результатов
        ttk.Label(
            self.result_frame,
            text=f"Ежемесячный платеж: {monthly_payment:,.2f} ₽",
            font=("Arial", 12, "bold"),
        ).pack(pady=5)
        ttk.Label(
            self.result_frame,
            text=f"Последний платеж: {last_payment:,.2f} ₽",
            font=("Arial", 10),
        ).pack(pady=2)
        ttk.Label(
            self.result_frame,
            text=f"Общая сумма выплат: {total_payment:,.2f} ₽",
            font=("Arial", 10),
        ).pack(pady=2)
        ttk.Label(
            self.result_frame,
            text=f"Переплата: {overpayment:,.2f} ₽",
            font=("Arial", 10),
        ).pack(pady=2)

        # График платежей
        self.create_annuity_schedule(amount, monthly_rate, monthly_payment, term_months)

    def calculate_differentiated(self, amount, annual_rate, term_months):
        # Очистка предыдущих результатов
        for widget in self.result_frame.winfo_children():
            widget.destroy()

        monthly_rate = annual_rate / 12 / 100
        principal_payment = amount / term_months

        # Создание таблицы
        table_frame = ttk.Frame(self.result_frame)
        table_frame.pack(fill="both", expand=True, pady=10)

        # Создание Treeview для таблицы
        columns = (
            "month",
            "debt_before",
            "principal",
            "interest",
            "total",
            "remaining",
        )
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)

        # Настройка заголовков
        tree.heading("month", text="Месяц")
        tree.heading("debt_before", text="Долг до выплаты")
        tree.heading("principal", text="Основной долг")
        tree.heading("interest", text="Проценты")
        tree.heading("total", text="Общий платеж")
        tree.heading("remaining", text="Остаток долга")

        # Настройка ширины колонок
        tree.column("month", width=80)
        tree.column("debt_before", width=120)
        tree.column("principal", width=120)
        tree.column("interest", width=120)
        tree.column("total", width=120)
        tree.column("remaining", width=120)

        # Добавление scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Расчет платежей
        remaining_debt = amount
        total_payment = 0
        total_interest = 0

        for month in range(1, term_months + 1):
            debt_before_payment = remaining_debt  # Долг до выплаты
            interest_payment = remaining_debt * monthly_rate
            total_monthly_payment = principal_payment + interest_payment
            remaining_debt -= principal_payment

            # Добавление строки в таблицу
            tree.insert(
                "",
                "end",
                values=(
                    month,
                    f"{debt_before_payment:,.2f}",
                    f"{principal_payment:,.2f}",
                    f"{interest_payment:,.2f}",
                    f"{total_monthly_payment:,.2f}",
                    f"{max(remaining_debt, 0):,.2f}",
                ),
            )

            total_payment += total_monthly_payment
            total_interest += interest_payment

        # Вывод итогов
        ttk.Label(
            self.result_frame,
            text=f"Общая сумма выплат: {total_payment:,.2f} ₽ | Переплата: {total_interest:,.2f} ₽ ({total_interest/amount*100:.1f}%)",
            font=("Arial", 10, "bold"),
        ).pack(pady=5)

    def create_annuity_schedule(
        self, amount, monthly_rate, monthly_payment, term_months
    ):
        # Создание фрейма для графика платежей
        schedule_frame = ttk.LabelFrame(
            self.result_frame, text="Полный график платежей", padding=5
        )
        schedule_frame.pack(fill="both", expand=True, pady=10)

        # Создание таблицы
        columns = (
            "month",
            "debt_before",
            "payment",
            "principal",
            "interest",
            "remaining",
        )
        tree = ttk.Treeview(schedule_frame, columns=columns, show="headings", height=15)

        # Настройка заголовков
        tree.heading("month", text="Месяц")
        tree.heading("debt_before", text="Долг до выплаты")
        tree.heading("payment", text="Ежемесячный платеж")
        tree.heading("principal", text="Основной долг")
        tree.heading("interest", text="Проценты")
        tree.heading("remaining", text="Остаток долга")

        # Настройка ширины колонок
        tree.column("month", width=80)
        tree.column("debt_before", width=120)
        tree.column("payment", width=150)
        tree.column("principal", width=120)
        tree.column("interest", width=120)
        tree.column("remaining", width=120)

        # Добавление scrollbar
        scrollbar = ttk.Scrollbar(schedule_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Расчет полного графика платежей
        remaining_debt = amount

        for month in range(1, term_months + 1):
            debt_before_payment = remaining_debt  # Долг до выплаты
            interest_payment = remaining_debt * monthly_rate
            principal_payment = monthly_payment - interest_payment
            remaining_debt -= principal_payment

            # Корректировка для последнего платежа
            if month == term_months:
                principal_payment += remaining_debt
                monthly_payment_adjusted = monthly_payment + remaining_debt
                remaining_debt = 0
            else:
                monthly_payment_adjusted = monthly_payment

            tree.insert(
                "",
                "end",
                values=(
                    month,
                    f"{debt_before_payment:,.2f}",
                    f"{monthly_payment_adjusted:,.2f}",
                    f"{principal_payment:,.2f}",
                    f"{interest_payment:,.2f}",
                    f"{max(remaining_debt, 0):,.2f}",
                ),
            )


def main():
    root = tk.Tk()
    app = CreditCalculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
