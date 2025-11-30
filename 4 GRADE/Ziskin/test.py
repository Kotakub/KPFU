def calculate_annuity_loan(principal, annual_rate, months):
    """
    Расчет аннуитетного кредита

    Args:
        principal: сумма кредита
        annual_rate: годовая процентная ставка (в десятичной форме, например 0.12 для 12%)
        months: срок кредита в месяцах

    Returns:
        dict: информация о платежах
    """
    # Месячная процентная ставка
    monthly_rate = annual_rate / 12

    # Расчет аннуитетного платежа
    annuity_payment = (
        principal
        * (monthly_rate * (1 + monthly_rate) ** months)
        / ((1 + monthly_rate) ** months - 1)
    )

    # Инициализация переменных
    remaining_balance = principal
    payments = []
    total_interest = 0

    print(f"Сумма кредита: {principal:,.2f} руб.")
    print(f"Годовая ставка: {annual_rate * 100:.2f}%")
    print(f"Срок: {months} месяцев")
    print(f"Аннуитетный платеж: {annuity_payment:,.2f} руб.")
    print("\nГрафик платежей:")
    print("Месяц | Остаток долга | Основной долг | Проценты | Платеж")
    print("-" * 60)

    for month in range(1, months + 1):
        # Расчет процентов за месяц
        interest_payment = remaining_balance * monthly_rate
        # Расчет основного долга
        principal_payment = annuity_payment - interest_payment
        # Обновление остатка долга
        remaining_balance -= principal_payment

        # Корректировка последнего платежа
        if month == months:
            principal_payment += remaining_balance
            annuity_payment = principal_payment + interest_payment
            remaining_balance = 0

        total_interest += interest_payment

        payments.append(
            {
                "month": month,
                "remaining_balance": remaining_balance,
                "principal_payment": principal_payment,
                "interest_payment": interest_payment,
                "total_payment": annuity_payment,
            }
        )

        print(
            f"{month:5d} | {remaining_balance:13.2f} | {principal_payment:13.2f} | {interest_payment:8.2f} | {annuity_payment:8.2f}"
        )

    print("-" * 60)
    print(f"Общая сумма выплат: {principal + total_interest:,.2f} руб.")
    print(f"Общая сумма процентов: {total_interest:,.2f} руб.")

    return {
        "monthly_payment": annuity_payment,
        "total_payment": principal + total_interest,
        "total_interest": total_interest,
        "payments": payments,
    }


# Пример использования
if __name__ == "__main__":
    # Кредит: 1 000 000 руб на 5 лет под 12% годовых
    result = calculate_annuity_loan(principal=1000000, annual_rate=0.05, months=36)
