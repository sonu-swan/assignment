import requests
import matplotlib.pyplot as plt

URL = "https://raw.githubusercontent.com/sonu-swan/StudentsData/main/students.json"

def fetch_students():
    try:
        r = requests.get(URL, timeout=30)
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError) as e:
        print("api error:", e)
        return []

#sanitize and clean the data, remove bad rows, and return a list of tuples (name, score)
def clean_students(data):
    students = []
    for s in data:
        if not isinstance(s, dict):
            continue
        name = s.get("name")
        try:
            score = float(s.get("score"))
        except (TypeError, ValueError):
            print("Skipping bad row:", s)
            continue
        if not name or not 0 <= score <= 100:
            print("Skipping bad row:", s)
            continue
        students.append((name, score))
    return students

#calculate average score of students
def calculate_average(students):
    return sum(score for _, score in students) / len(students)

#draw chart for students scores with average line
def draw_chart(students, avg):
    names = [n for n, _ in students]
    scores = [s for _, s in students]

    plt.figure(figsize=(10, 6))
    plt.bar(names, scores, color="steelblue")
    plt.axhline(avg, color="red", linestyle="--", label=f"Average: {avg:.2f}")
    plt.title("Student Test Scores")
    plt.xlabel("Student")
    plt.ylabel("Score")
    plt.ylim(0, 100)
    plt.legend()
    plt.tight_layout()
    plt.savefig("scores_chart.png")
    plt.show()

#student scores main function to fetch, clean, calculate average and draw chart
def main():
    data = fetch_students()
    students = clean_students(data)
    if not students:
        print("No valid data.")
        return
    avg = calculate_average(students)
    print(f"Students: {len(students)}")
    print(f"Average score: {avg:.2f}")
    draw_chart(students, avg)


if __name__ == "__main__":
    main()