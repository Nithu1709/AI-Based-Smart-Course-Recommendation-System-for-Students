
import csv
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Check possible dataset locations
POSSIBLE_PATHS = [
    os.path.join(BASE_DIR, "data", "course_dataset.csv"),
    os.path.join(BASE_DIR, "backend", "data", "course_dataset.csv"),
    os.path.join(BASE_DIR, "course_dataset.csv"),
    os.path.join(os.path.dirname(__file__), "course_dataset.csv"),
    os.path.join(os.path.dirname(__file__), "data", "course_dataset.csv")
]


def find_dataset():

    for path in POSSIBLE_PATHS:
        if os.path.isfile(path):
            return path

    return None


def normalize(value):
    return str(value or "").strip().lower()


def recommend_courses(domain, skills):

    recommendations = []

    dataset_path = find_dataset()

    print("\n======= SKILLBLOOM DEBUG =======")
    print("DATASET PATH:", dataset_path)

    if not dataset_path:
        print("ERROR: course_dataset.csv not found!")
        return []

    selected_domain = normalize(domain)

    # Accept comma-separated skills
    user_skills = [
        normalize(skill)
        for skill in skills.split(",")
        if normalize(skill)
    ]

    print("SELECTED DOMAIN:", selected_domain)
    print("USER SKILLS:", user_skills)

    try:

        with open(
            dataset_path,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames:
                print("ERROR: CSV is empty!")
                return []

            # Normalize CSV column names
            reader.fieldnames = [
                name.strip().replace("\ufeff", "")
                for name in reader.fieldnames
            ]

            print("CSV COLUMNS:", reader.fieldnames)

            required = [
                "Course", "Domain", "Description",
                "Skills", "Level", "Link"
            ]

            if not all(col in reader.fieldnames for col in required):
                print("ERROR: CSV column names do not match!")
                return []

            for course in reader:

                course_domain = normalize(course.get("Domain"))

                if course_domain != selected_domain:
                    continue

                course_skills = normalize(course.get("Skills"))

                matched_skills = [
                    skill for skill in user_skills
                    if re.search(
                        r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])",
                        course_skills
                    )
                ]

                recommendations.append({
                    "Course": course.get("Course", "").strip(),
                    "Level": course.get("Level", "").strip(),
                    "Score": len(matched_skills),
                    "Description": course.get("Description", "").strip(),
                    "Link": course.get("Link", "").strip()
                })

        # Matching courses first
        recommendations.sort(
            key=lambda item: item["Score"],
            reverse=True
        )

        print("TOTAL COURSES:", len(recommendations))
        print("================================\n")

        return recommendations

    except Exception as error:
        print("ERROR:", error)
        return []
