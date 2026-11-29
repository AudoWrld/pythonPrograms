import random


def get_difficulty():
    levels = {
        "easy": (20, 6),
        "medium": (50, 7),
        "hard": (100, 7),
    }
    while True:
        choice = input("Choose difficulty (easy/medium/hard): ").strip().lower()
        if choice in levels:
            return levels[choice]
        print("Please type easy, medium, or hard.")


def check_guess(guess, secret):
    if guess > secret:
        return "high"
    elif guess < secret:
        return "low"
    else:
        return "correct"


def get_guess(max_number):
    while True:
        raw = input("Guess: ")
        try:
            guess = int(raw)
        except ValueError:
            print("That's not a number. Try again.")
            continue
        if not 1 <= guess <= max_number:
            print(f"Pick a number between 1 and {max_number}.")
            continue
        return guess


def play_round(max_number, max_tries):
    secret = random.randint(1, max_number)
    print(f"I'm thinking of a number between 1 and {max_number}. You have {max_tries} tries.\n")

    tries_used = 0
    while tries_used < max_tries:
        guess = get_guess(max_number)
        tries_used += 1
        result = check_guess(guess, secret)

        if result == "correct":
            print(f"🎉 Correct! You got it in {tries_used} tries.\n")
            return True

        tries_left = max_tries - tries_used
        if tries_left > 0:
            print(f"Too {result}! {tries_left} tries left.")

    print(f"Out of tries! The number was {secret}.\n")
    return False


def main():
    wins = 0
    games = 0

    while True:
        max_number, max_tries = get_difficulty()
        won = play_round(max_number, max_tries)
        games += 1
        if won:
            wins += 1

        again = input("Play again? (y/n): ").strip().lower()
        if again != "y":
            break
        print()

    print(f"Thanks for playing! You won {wins} of {games} games.")


main()