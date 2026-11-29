from datetime import date, datetime


def get_user_birthdate():
    while True:
        raw = input("Enter your birthdate (YYYY-MM-DD): ")
        try:
            birthdate = datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")
            continue
        if birthdate > date.today():
            print("Birthdate can't be in the future.")
            continue
        return birthdate


def calculate_age(birthdate):
    today = date.today()
    return (
        today.year
        - birthdate.year
        - ((today.month, today.day) < (birthdate.month, birthdate.day))
    )


def birthday_in_year(birthdate, year):
    try:
        return birthdate.replace(year=year)
    except ValueError:
        return date(year, 3, 1)


def get_next_birthday(birthdate):
    today = date.today()
    next_bday = birthday_in_year(birthdate, today.year)
    if next_bday < today:
        next_bday = birthday_in_year(birthdate, today.year + 1)
    return next_bday


def days_until_birthday(birthdate):
    return (get_next_birthday(birthdate) - date.today()).days


def draw_cake(age):
    candles = min(age, 20)                  
    width = max(candles * 2 + 3, 18)      

    flames = " ".join("i" * candles)
    sticks = " ".join("|" * candles)

    print(" " + flames.center(width))
    print(" " + sticks.center(width))
    print(" " + "~" * width)
    print(" |" + " " * (width - 2) + "|")
    print(" |" + "HAPPY BIRTHDAY".center(width - 2) + "|")
    print(" |" + " " * (width - 2) + "|")
    print(" " + "=" * width)


def main():
    birthdate = get_user_birthdate()
    age = calculate_age(birthdate)
    days = days_until_birthday(birthdate)
    weekday = get_next_birthday(birthdate).strftime("%A")

    print(f"\nYou are {age} years old.")
    if days == 0:
        print("Happy birthday! 🎉\n")
        draw_cake(age)
    else:
        print(f"Your next birthday is in {days} days.")
        print(f"It falls on a {weekday}.")


main()