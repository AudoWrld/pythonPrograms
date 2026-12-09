current_balance = 1000.0

commands = {1: "Check Balance", 2: "Deposit", 3: "Withdraw", 4: "Exit"}


def check_balance():
    print(f"\nYour current balance is: ${current_balance:.2f}")


def deposit(amount):
    global current_balance

    if amount <= 0:
        print("Deposit amount must be positive.")
        return

    current_balance += amount
    print(f"Deposited ${amount:.2f}. " f"New balance: ${current_balance:.2f}")


def withdraw(amount):
    global current_balance

    if amount <= 0:
        print("Withdrawal amount must be positive.")
        return

    if amount > current_balance:
        print("Insufficient funds.")
        return

    current_balance -= amount
    print(f"Withdrew ${amount:.2f}. " f"New balance: ${current_balance:.2f}")


def main():
    print("Welcome to the ATM Simulator!")

    while True:
        print("\n========== ATM MENU ==========")

        for key, value in commands.items():
            print(f"{key}. {value}")

        print("==============================")

        command = input("Choose an option: ").strip()

        try:
            command = int(command)
        except ValueError:
            print("Invalid command. Please enter a number.")
            continue

        if command == 1:
            check_balance()

        elif command == 2:
            try:
                amount = float(input("Enter amount to deposit: "))
                deposit(amount)
            except ValueError:
                print("Invalid amount. Please enter a numeric value.")

        elif command == 3:
            try:
                amount = float(input("Enter amount to withdraw: "))
                withdraw(amount)
            except ValueError:
                print("Invalid amount. Please enter a numeric value.")

        elif command == 4:
            print("Thank you for using the ATM Simulator. Goodbye!")
            break

        else:
            print("Invalid command. Please try again.")


if __name__ == "__main__":
    main()
