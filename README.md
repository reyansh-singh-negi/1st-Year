# 📊 Student Attendance & Shortage Predictor

A lightweight, local desktop application built in Python to manage student attendance, track subject-wise records, and intelligently predict the exact number of consecutive classes a student needs to attend to recover from an attendance shortage. 

Designed with zero external dependencies, this application runs entirely on Python's standard library and uses local CSV storage, making it perfect for rapid deployment and local university or campus utility use.

## ✨ Key Features

* **Role-Based Access Control (RBAC):** Distinct login environments and permissions for `admin` and `student` roles.
* **Shortage Prediction Engine:** Automatically calculates the exact number of extra classes required to reach a target attendance threshold (default 75%).
* **Cryptographic Security:** Secures all user credentials using PBKDF2 HMAC-SHA256 password hashing (200,000 rounds) with randomized salting.
* **Zero-Dependency GUI:** Provides a clean, responsive desktop interface built entirely with Python's built-in `tkinter` library.
* **Subject-Wise Tracking:** Monitors held and attended classes across specific curriculum subjects (e.g., Calculus, Digital Design, Web Development).
* **Flat-File Storage:** Uses automated local `.csv` files (`students.csv`, `subject_attendance.csv`, `users.csv`) for database-free persistence.

---

## 🗂️ Project Structure

The project is modularized into three core Python files to separate the graphical interface, the data logic, and the security protocols:

* **`desktop_app.py`** 
  The main entry point. Provides the GUI components, screen navigation, and user input handling. It dynamically routes users to either the Admin Dashboard (for student onboarding and attendance marking) or the Student Dashboard (for viewing personal shortage metrics) based on their authenticated role.
* **`attendance.py`** 
  The core data engine. Handles all file I/O operations for reading and writing student data and subject records. It houses the mathematical logic required to compute attendance percentages and calculate recovery paths for students falling below the minimum threshold.
* **`auth.py`** 
  The authentication and security module. Manages user provisioning, session login validation, and password updates while strictly enforcing cryptographic hashing standards so plaintext passwords are never stored or exposed.

---

## 🚀 Getting Started

### Prerequisites
* **Python 3.x** installed on your system.
* No external `pip` packages are required (uses built-in `tkinter`, `csv`, `math`, `hashlib`, and `hmac`).


### First-Run Setup
Upon running the application for the very first time, it will detect that no users exist and automatically launch the **Create First Admin** screen. 
1. Enter a secure username and password to establish your administrative account.
2. Log in using the newly created admin credentials.
3. Begin adding students via the **Add Student** menu. (Creating a student automatically provisions a `student` login credential for them).

---

## 🛠️ Usage Guide

### For Administrators
* **Add Student:** Register a new student by providing their Student ID, Name, and an initial login password.
* **Mark Attendance:** Select a student and a subject, then toggle between *Present* or *Absent*. Each save increments the total classes held.
* **All Student Records:** View a master tabular database of every student, their subjects, and current attendance percentages.
* **Subject Summary:** Enter any Student ID to generate a granular breakdown of their standing, including a forecast of how many extra classes they need to meet the 75% threshold.

### For Students
* Log in using your assigned Student ID and password.
* Access the **My Subject Attendance** dashboard to view your current percentages, total classes attended versus held, and real-time shortage predictions for your active coursework.

---

## 👨‍💻 Author

**Reyansh Singh Negi**  
GitHub: [@reyansh-singh-negi](https://github.com/reyansh-singh-negi)
