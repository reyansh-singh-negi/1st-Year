import math
import tkinter as tk
from tkinter import messagebox, ttk

from attendance import (
    SUBJECTS, add_student, get_all_subject_summaries,
    get_dashboard_stats, get_student, load_students, mark_subject_attendance
)
from auth import (
    add_student_user, admin_exists, change_password,
    create_first_admin, login, user_exists
)

root = None
current_user = None
BG = "#f4f6fa"
BLUE = "#dbe8f7"


def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()


def heading(title):
    tk.Label(root, text=title, font=("Arial", 17, "bold"),
             bg=BLUE, pady=14).pack(fill="x")


def button(parent, text, command):
    tk.Button(parent, text=text, command=command, width=25,
              bg=BLUE, pady=5).pack(pady=5)


def page(title):
    clear_screen()
    heading(title)

    bar = tk.Frame(root, bg=BG)
    bar.pack(fill="x", padx=15, pady=10)
    tk.Button(bar, text="Home", command=home_screen).pack(side="left")
    tk.Button(bar, text="Logout", command=login_screen).pack(side="right")

    body = tk.Frame(root, bg=BG)
    body.pack(fill="both", expand=True, padx=18, pady=5)
    return body


def require_admin():
    if current_user is None or current_user["role"] != "admin":
        messagebox.showerror("Access denied", "Only Admin can do this.")
        return False
    return True


def setup_screen():
    clear_screen()
    heading("Create First Admin")
    box = tk.Frame(root, bg=BG)
    box.pack(pady=35)

    tk.Label(box, text="Username", bg=BG).pack()
    username = tk.Entry(box, width=32)
    username.pack(pady=6)
    tk.Label(box, text="Password", bg=BG).pack()
    password = tk.Entry(box, show="*", width=32)
    password.pack(pady=6)
    tk.Label(box, text="Confirm password", bg=BG).pack()
    confirm = tk.Entry(box, show="*", width=32)
    confirm.pack(pady=6)

    def save():
        if password.get() != confirm.get():
            messagebox.showerror("Error", "Passwords do not match.")
            return
        ok, message = create_first_admin(
            username.get(), password.get(), minimum_length=1
        )
        if ok:
            messagebox.showinfo("Success", message)
            login_screen()
        else:
            messagebox.showerror("Error", message)

    button(box, "Create Admin", save)


def login_screen():
    global current_user
    current_user = None
    clear_screen()
    heading("Student Attendance - Login")
    box = tk.Frame(root, bg=BG)
    box.pack(pady=50)

    tk.Label(box, text="Username", bg=BG).pack()
    username = tk.Entry(box, width=32)
    username.pack(pady=6)
    tk.Label(box, text="Password", bg=BG).pack()
    password = tk.Entry(box, show="*", width=32)
    password.pack(pady=6)

    def submit():
        global current_user
        account = login(username.get(), password.get())
        if account is None:
            messagebox.showerror("Error", "Wrong username or password.")
            return
        current_user = account
        home_screen()

    button(box, "Login", submit)
    root.bind("<Return>", lambda event: submit())


def home_screen():
    root.unbind("<Return>")
    body = page("Attendance Dashboard")

    if current_user["role"] == "admin":
        total, shortage = get_dashboard_stats()
        tk.Label(body, text=f"Total students: {total}    Students below 75%: {shortage}",
                 font=("Arial", 12), bg=BG).pack(pady=16)
        button(body, "Add Student", add_student_screen)
        button(body, "Mark Attendance", attendance_screen)
        button(body, "All Student Records", all_students_screen)
        button(body, "Subject Summary", summary_screen)
    else:
        student = get_student(current_user["student_id"])
        name = student["name"] if student else current_user["username"]
        tk.Label(body, text="Welcome, " + name,
                 font=("Arial", 13), bg=BG).pack(pady=18)
        button(body, "My Subject Attendance", summary_screen)

    button(body, "Change Password", password_screen)


def add_student_screen():
    if not require_admin():
        return
    body = page("Add Student")

    tk.Label(body, text="Student ID", bg=BG).pack()
    student_id = tk.Entry(body, width=35)
    student_id.pack(pady=5)
    tk.Label(body, text="Name", bg=BG).pack()
    name = tk.Entry(body, width=35)
    name.pack(pady=5)
    tk.Label(body, text="Login password", bg=BG).pack()
    password = tk.Entry(body, width=35, show="*")
    password.pack(pady=5)

    def save():
        if not require_admin():
            return
        sid = student_id.get().strip()
        if not password.get():
            messagebox.showerror("Error", "Please enter a password.")
            return
        if user_exists(sid):
            messagebox.showerror("Error", "Username already in use.")
            return
        ok, message = add_student(sid, name.get())
        if not ok:
            messagebox.showerror("Error", message)
            return
        ok, message = add_student_user(
            sid, password.get(), minimum_length=1
        )
        if ok:
            messagebox.showinfo("Success", "Student and login created.")
            home_screen()
        else:
            messagebox.showerror("Error", "Student saved, but login failed: " + message)

    button(body, "Save Student", save)


def attendance_screen():
    if not require_admin():
        return
    body = page("Mark Subject Attendance")

    tk.Label(body, text="Student ID", bg=BG).pack()
    student_id = tk.Entry(body, width=35)
    student_id.pack(pady=6)
    tk.Label(body, text="Subject", bg=BG).pack()
    subject = ttk.Combobox(body, values=SUBJECTS, state="readonly", width=40)
    subject.current(0)
    subject.pack(pady=6)

    status = tk.StringVar(value="Present")
    tk.Radiobutton(body, text="Present", variable=status,
                   value="Present", bg=BG).pack()
    tk.Radiobutton(body, text="Absent", variable=status,
                   value="Absent", bg=BG).pack()

    def save():
        if not require_admin():
            return
        ok, message = mark_subject_attendance(
            student_id.get(), subject.get(), status.get()
        )
        if ok:
            messagebox.showinfo("Success", message)
            student_id.delete(0, tk.END)
        else:
            messagebox.showerror("Error", message)

    button(body, "Save Attendance", save)
    tk.Label(body, text="Each save adds one class to the selected subject.",
             fg="#555", bg=BG).pack(pady=10)


def all_students_screen():
    if not require_admin():
        return
    body = page("All Student Records")
    columns = ("ID", "Name", "Subject", "Held", "Attended", "%")
    table = ttk.Treeview(body, columns=columns, show="headings")
    sizes = (115, 120, 260, 65, 80, 85)
    for title, size in zip(columns, sizes):
        table.heading(title, text=title)
        table.column(title, width=size, minwidth=55)

    for student in load_students():
        for record in get_all_subject_summaries(student["student_id"]):
            pct = "N/A" if record["percentage"] is None else f"{record['percentage']:.1f}%"
            table.insert("", "end", values=(
                student["student_id"], student["name"], record["subject"],
                record["held"], record["attended"], pct
            ))

    scrollbar = ttk.Scrollbar(body, orient="vertical", command=table.yview)
    table.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    table.pack(side="left", fill="both", expand=True)


def summary_screen():
    body = page("Attendance and Shortage Summary")
    if current_user["role"] == "admin":
        tk.Label(body, text="Student ID", bg=BG).pack()
        student_id = tk.Entry(body, width=28)
        student_id.pack(pady=5)
    else:
        student_id = None
        tk.Label(body, text="Your student ID: " + current_user["student_id"],
                 bg=BG).pack(pady=5)

    tk.Label(body, text="Minimum attendance (%)", bg=BG).pack()
    minimum_entry = tk.Entry(body, width=12)
    minimum_entry.insert(0, "75")
    minimum_entry.pack(pady=5)

    message_label = tk.Label(body, text="", bg=BG)
    message_label.pack(pady=7)
    columns = ("Subject", "Held", "Attended", "Percentage", "Extra Classes", "Status")
    table = ttk.Treeview(body, columns=columns, show="headings", height=6)
    widths = (280, 55, 75, 90, 105, 175)
    for title, width in zip(columns, widths):
        table.heading(title, text=title)
        table.column(title, width=width, minwidth=55)
    table.pack(fill="both", expand=True, pady=8)

    def calculate():
        try:
            minimum = float(minimum_entry.get())
            if not math.isfinite(minimum) or not 0 <= minimum <= 100:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Enter a number from 0 to 100.")
            return

        sid = student_id.get().strip() if student_id else current_user["student_id"]
        rows = get_all_subject_summaries(sid, minimum)
        if rows is None:
            messagebox.showerror("Error", "Student not found.")
            return

        for item in table.get_children():
            table.delete(item)
        message_label.config(text="Student: " + rows[0]["name"] + " (" + sid + ")")
        for row in rows:
            pct = "N/A" if row["percentage"] is None else f"{row['percentage']:.2f}%"
            if row["percentage"] is None:
                extra = "N/A"
            elif row["extra_classes"] is None:
                extra = "Not possible"
            else:
                extra = str(row["extra_classes"])
            table.insert("", "end", values=(
                row["subject"], row["held"], row["attended"],
                pct, extra, row["status"]
            ))

    button(body, "Show Summary", calculate)
    if current_user["role"] == "student":
        calculate()


def password_screen():
    body = page("Change Password")
    tk.Label(body, text="Current password", bg=BG).pack()
    old_password = tk.Entry(body, show="*", width=30)
    old_password.pack(pady=7)
    tk.Label(body, text="New password", bg=BG).pack()
    new_password = tk.Entry(body, show="*", width=30)
    new_password.pack(pady=7)

    def save():
        ok, message = change_password(
            current_user["username"], old_password.get(), new_password.get(),
            minimum_length=1
        )
        if ok:
            messagebox.showinfo("Success", message)
            home_screen()
        else:
            messagebox.showerror("Error", message)

    button(body, "Update Password", save)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Student Attendance and Shortage Predictor")
    root.geometry("930x630")
    root.configure(bg=BG)

    if admin_exists():
        login_screen()
    else:
        setup_screen()

    root.mainloop()

