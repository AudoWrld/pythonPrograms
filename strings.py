while True:
    name = input("Enter your name: ").strip()
    if name.replace(" ", "").isalpha():
        break
    print("Invalid. Enter letters only.")

print(f"Your name is {name}")