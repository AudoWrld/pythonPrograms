from datetime import datetime, time


def get_current_date():
    return datetime.now().date()


def get_user_birthdate():
    while True:
        raw = input("Enter your birthdate (YYYY-MM-DD): ")
        try:
            birthdate = datetime.strptime(raw, "%Y-%m-%d").date()
            return birthdate
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")


def calculate_age():
    birthdate = get_user_birthdate()
    today = get_current_date()
    age = (
        today.year
        - birthdate.year
        - ((today.month, today.day) < (birthdate.month, birthdate.day))
    )
    return age


def check_adult():
    age = calculate_age()
    if age >= 18:
        print(f"You are an adult, {age}")
    else:
        print(f"You are underage, {age}")


check_adult()
