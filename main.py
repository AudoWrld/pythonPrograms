import random

attempts = 0
max_attempts = 3

secret_number = random.randint(1, 10)


def check_guess(guess):
    if guess == secret_number:
        return "Congratulations! You've guessed the secret number."
    if guess < secret_number:
        return "Your guess is too low. Try again."
    return "Your guess is too high. Try again."


while True:
    user_input = input("Enter your guess (or type 'exit' to quit): ")

    if user_input.lower() == "exit":
        print("Thanks for playing! Goodbye.")
        break

    try:
        guess = int(user_input)
        attempts += 1
        result = check_guess(guess)
        print(result)

        if guess == secret_number:
            print(f"It took you {attempts} attempts to guess the number.")
            break
        if attempts >= max_attempts:
            print(
                f"Sorry, you've reached the maximum number of attempts. The secret number was {secret_number}."
            )
            break
    except ValueError:
        print("Please enter a valid number.")
