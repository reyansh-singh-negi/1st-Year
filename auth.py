"""Basic login system for admin and student accounts."""

import csv
import hashlib
import hmac
import os
import secrets

FILE_NAME = os.path.join(os.path.dirname(__file__), "users.csv")
FIELDS = ["username", "password", "role", "student_id"]


def load_users():
    if not os.path.exists(FILE_NAME):
        return []
    with open(FILE_NAME, "r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def save_users(users):
    with open(FILE_NAME, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(users)


def hash_password(password):
    salt = secrets.token_hex(16)
    rounds = 200000
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt.encode(), rounds
    ).hex()
    return f"pbkdf2_sha256${rounds}${salt}${digest}"


def check_password(password, stored):
    try:
        parts = stored.split("$")
        if len(parts) == 4 and parts[0] == "pbkdf2_sha256":
            rounds = int(parts[1])
            salt, expected = parts[2], parts[3]
        elif len(parts) == 2:
            # Supports passwords saved by the earlier version of auth.py.
            rounds = 100000
            salt, expected = parts
        else:
            return False

        if not 1 <= rounds <= 1000000:
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), salt.encode(), rounds
        ).hex()
        return hmac.compare_digest(digest, expected)
    except (ValueError, AttributeError):
        return False


def admin_exists():
    for user in load_users():
        if user["role"] == "admin":
            return True
    return False


def user_exists(username):
    return any(user["username"] == username.strip() for user in load_users())


def create_first_admin(username, password, minimum_length=8):
    username = username.strip()
    if admin_exists():
        return False, "An admin account already exists."
    if not username or not password:
        return False, "Enter a username and password."
    if len(password) < minimum_length:
        return False, f"Password must have at least {minimum_length} characters."
    if user_exists(username):
        return False, "Username already exists."

    users = load_users()
    users.append({
        "username": username,
        "password": hash_password(password),
        "role": "admin",
        "student_id": "",
    })
    save_users(users)
    return True, "Admin account created."


def add_student_user(student_id, password, minimum_length=8):
    student_id = student_id.strip()
    if not student_id or not password:
        return False, "Enter a student ID and password."
    if len(password) < minimum_length:
        return False, f"Password must have at least {minimum_length} characters."
    if user_exists(student_id):
        return False, "Username already exists."

    users = load_users()
    users.append({
        "username": student_id,
        "password": hash_password(password),
        "role": "student",
        "student_id": student_id,
    })
    save_users(users)
    return True, "Student login created."


def login(username, password):
    for user in load_users():
        if user["username"] == username.strip():
            if check_password(password, user["password"]):
                # Never put the password hash in a session.
                return {
                    "username": user["username"],
                    "role": user["role"],
                    "student_id": user["student_id"],
                }
    return None


def change_password(username, old_password, new_password, minimum_length=8):
    if not new_password:
        return False, "New password cannot be empty."
    if len(new_password) < minimum_length:
        return False, f"New password must have at least {minimum_length} characters."

    users = load_users()
    for user in users:
        if user["username"] == username:
            if not check_password(old_password, user["password"]):
                return False, "Current password is incorrect."
            user["password"] = hash_password(new_password)
            save_users(users)
            return True, "Password updated."
    return False, "Account not found."
