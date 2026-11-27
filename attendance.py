"""Student and subject-wise attendance calculations (CSV storage)."""

import csv
import math
import os

FOLDER = os.path.dirname(__file__)
STUDENTS_FILE = os.path.join(FOLDER, "students.csv")
SUBJECT_FILE = os.path.join(FOLDER, "subject_attendance.csv")

SUBJECTS = [
    "Calculus",
    "Environmental Studies",
    "ECE",
    "Digital Design",
    "Computational Thinking and Programming",
    "Web Development",
]

# Keep old attendance columns so existing students.csv files still work.
STUDENT_FIELDS = ["student_id", "name", "classes_held", "classes_attended"]
SUBJECT_FIELDS = ["student_id", "subject", "classes_held", "classes_attended"]


def load_students():
    if not os.path.exists(STUDENTS_FILE):
        return []

    students = []
    with open(STUDENTS_FILE, "r", newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            student_id = (row.get("student_id") or "").strip()
            name = (row.get("name") or "").strip()
            if student_id and name:
                students.append({
                    "student_id": student_id,
                    "name": name,
                    "classes_held": row.get("classes_held") or "0",
                    "classes_attended": row.get("classes_attended") or "0",
                })
    return students


def save_students(students):
    with open(STUDENTS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(students)


def get_student(student_id):
    for student in load_students():
        if student["student_id"] == student_id.strip():
            return student
    return None


def add_student(student_id, name):
    student_id = student_id.strip()
    name = name.strip()

    if not student_id or not name:
        return False, "Enter student ID and name."

    if get_student(student_id):
        return False, "Student ID already exists."

    students = load_students()
    students.append({
        "student_id": student_id,
        "name": name,
        "classes_held": "0",
        "classes_attended": "0",
    })
    save_students(students)
    return True, "Student added."


def load_subject_records():
    if not os.path.exists(SUBJECT_FILE):
        return []

    records = []
    with open(SUBJECT_FILE, "r", newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            try:
                held = int(row["classes_held"])
                attended = int(row["classes_attended"])
                if held < 0 or attended < 0 or attended > held:
                    continue
                if row["subject"] not in SUBJECTS:
                    continue
                records.append({
                    "student_id": row["student_id"],
                    "subject": row["subject"],
                    "classes_held": held,
                    "classes_attended": attended,
                })
            except (KeyError, ValueError, TypeError):
                continue
    return records


def save_subject_records(records):
    with open(SUBJECT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=SUBJECT_FIELDS)
        writer.writeheader()
        writer.writerows(records)


def mark_subject_attendance(student_id, subject, status):
    student_id = student_id.strip()
    status = status.strip().title()

    if not get_student(student_id):
        return False, "Student not found."
    if subject not in SUBJECTS:
        return False, "Choose a valid subject."
    if status not in ("Present", "Absent"):
        return False, "Choose Present or Absent."

    records = load_subject_records()
    for record in records:
        if record["student_id"] == student_id and record["subject"] == subject:
            record["classes_held"] += 1
            if status == "Present":
                record["classes_attended"] += 1
            save_subject_records(records)
            return True, "Attendance saved for " + subject + "."

    records.append({
        "student_id": student_id,
        "subject": subject,
        "classes_held": 1,
        "classes_attended": 1 if status == "Present" else 0,
    })
    save_subject_records(records)
    return True, "Attendance saved for " + subject + "."


def get_subject_summary(student_id, subject, minimum=75):
    student = get_student(student_id)
    if student is None or subject not in SUBJECTS:
        return None

    minimum = float(minimum)
    if not math.isfinite(minimum) or not 0 <= minimum <= 100:
        raise ValueError("Minimum must be between 0 and 100.")

    held = 0
    attended = 0
    for record in load_subject_records():
        if record["student_id"] == student_id.strip() and record["subject"] == subject:
            held = record["classes_held"]
            attended = record["classes_attended"]
            break

    if held == 0:
        percentage = None
        status = "No classes recorded"
        extra_classes = None
    else:
        percentage = attended / held * 100
        if percentage >= minimum:
            status = "At or above minimum"
            extra_classes = 0
        else:
            status = "Below minimum"
            if minimum == 100:
                extra_classes = None  # 100% cannot be recovered after any absence.
            else:
                # Smallest whole x where (attended+x)/(held+x)*100 >= minimum
                extra_classes = math.ceil(
                    (minimum * held - 100 * attended) / (100 - minimum)
                )
                extra_classes = max(0, extra_classes)

    return {
        "student_id": student["student_id"],
        "name": student["name"],
        "subject": subject,
        "held": held,
        "attended": attended,
        "percentage": percentage,
        "status": status,
        "extra_classes": extra_classes,
    }


def get_all_subject_summaries(student_id, minimum=75):
    if get_student(student_id) is None:
        return None
    return [get_subject_summary(student_id, subject, minimum) for subject in SUBJECTS]


def get_dashboard_stats(minimum=75):
    students = load_students()
    shortage_count = 0
    for student in students:
        results = get_all_subject_summaries(student["student_id"], minimum)
        if any(item["percentage"] is not None and
               item["percentage"] < minimum for item in results):
            shortage_count += 1
    return len(students), shortage_count
