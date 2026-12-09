subjects = ["Math", "Science", "History", "English", "Art"]


def calculate_average(grades):
    if not grades:
        return 0
    return sum(grades) / len(grades)


def calculate_grade(average):
    if average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 50:
        return "D"
    else:
        return "F"


def main():
    grades = []
    for subject in subjects:
        while True:
            try:
                grade = float(input(f"Enter your grade for {subject}: "))
                if 0 <= grade <= 100:
                    grades.append(grade)
                    break
                else:
                    print("Please enter a grade between 0 and 100.")
            except ValueError:
                print("Invalid input. Please enter a numeric value.")

    average_grade = calculate_average(grades)
    print(f"Total marks: {sum(grades)}")
    print(f"Average: {average_grade:.1f}")
    final_grade = calculate_grade(average_grade)
    print(f"Final Grade: {final_grade}")


if __name__ == "__main__":
    main()
