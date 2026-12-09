name = input("Enter your name: ")
print(f"Hello, {name}! Welcome to the Tip Calculator.")
while True:
    def tip_calculator(bill_amount, tip_percentage):
        if bill_amount < 0 or tip_percentage < 0:
            raise ValueError("Bill amount and tip percentage must be non-negative.")

        tip_amount = (bill_amount * tip_percentage) / 100
        return tip_amount

    bill_amount = float(input("Enter the bill amount: "))
    tip_percentage = float(input("Enter the tip percentage: "))

    try:

        tip = tip_calculator(bill_amount, tip_percentage)
        print(f"The tip amount is: Ksh{tip:.2f}")
        print(f"The total amount to pay is: Ksh{bill_amount + tip:.2f}")
    except ValueError as e:
        print(e)
