import sqlite3
from pathlib import Path

# =====================================
# DATABASE CONNECTION
# =====================================

DB_PATH = Path(__file__).resolve().parent / "orphan.db"


def connect_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# =====================================
# CREATE TABLES
# =====================================

def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        employee_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        phone TEXT,
        job_title TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS children (
        child_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        room_num INTEGER,
        employee_id INTEGER,
        FOREIGN KEY (employee_id)
        REFERENCES employees(employee_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS donors (
        donor_id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        phone TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS donations (
        donation_id INTEGER PRIMARY KEY,
        donor_id INTEGER,
        amount REAL,
        donation_date TEXT,
        FOREIGN KEY (donor_id)
        REFERENCES donors(donor_id)
    )
    """)

    conn.commit()
    conn.close()


# =====================================
# INITIAL DATA
# =====================================

def insert_initial_data():

    employees = [
        (1, "Ahmed Mohamed", "01010000001", "Supervisor"),
        (2, "Mona Ali", "01010000002", "Caregiver"),
        (3, "Omar Hassan", "01010000003", "Teacher"),
        (4, "Sara Mahmoud", "01010000004", "Caregiver"),
        (5, "Khaled Samir", "01010000005", "Doctor"),
        (6, "Nour Adel", "01010000006", "Supervisor"),
        (7, "Hany Mostafa", "01010000007", "Caregiver"),
        (8, "Salma Tarek", "01010000008", "Teacher"),
        (9, "Youssef Ashraf", "01010000009", "Social Worker"),
        (10, "Mai Ibrahim", "01010000010", "Caregiver")
    ]

    children = [
        (1, "Ali Ahmed", 7, "Male", 1, 1),
        (2, "Omar Mohamed", 9, "Male", 1, 1),
        (3, "Youssef Ali", 8, "Male", 1, 1),
        (4, "Mariam Hassan", 6, "Female", 2, 2),
        (5, "Farida Ahmed", 10, "Female", 2, 2),
        (6, "Jana Mahmoud", 8, "Female", 2, 2),
        (7, "Adam Samir", 11, "Male", 3, 3),
        (8, "Malek Tarek", 9, "Male", 3, 3),
        (9, "Ziad Khaled", 7, "Male", 3, 3),
        (10, "Laila Mostafa", 5, "Female", 4, 4),
        (11, "Nour Ahmed", 8, "Female", 4, 4),
        (12, "Hana Ali", 9, "Female", 4, 4),
        (13, "Seif Mohamed", 12, "Male", 5, 5),
        (14, "Yassin Hassan", 10, "Male", 5, 5),
        (15, "Amr Mahmoud", 11, "Male", 5, 5),
        (16, "Rana Samir", 7, "Female", 6, 6),
        (17, "Hagar Adel", 9, "Female", 6, 6),
        (18, "Malak Ibrahim", 6, "Female", 6, 6),
        (19, "Kareem Ashraf", 8, "Male", 7, 7),
        (20, "Hamza Tarek", 10, "Male", 7, 7),
        (21, "Bilal Mostafa", 9, "Male", 7, 7),
        (22, "Reem Mohamed", 11, "Female", 8, 8),
        (23, "Nada Ahmed", 7, "Female", 8, 8),
        (24, "Salma Hassan", 10, "Female", 8, 8),
        (25, "Mazen Ali", 6, "Male", 9, 9),
        (26, "Fares Samir", 12, "Male", 9, 9),
        (27, "Tamer Khaled", 8, "Male", 9, 9),
        (28, "Yara Mahmoud", 9, "Female", 10, 10),
        (29, "Dina Mostafa", 6, "Female", 10, 10),
        (30, "Habiba Adel", 11, "Female", 10, 10)
    ]

    donors = [
        (1, "Mohamed Hassan", "01110000001"),
        (2, "Sara Ahmed", "01110000002"),
        (3, "Mahmoud Ali", "01110000003"),
        (4, "Nour Samir", "01110000004"),
        (5, "Khaled Ibrahim", "01110000005"),
        (6, "Mona Tarek", "01110000006"),
        (7, "Ahmed Adel", "01110000007"),
        (8, "Heba Mostafa", "01110000008"),
        (9, "Amr Youssef", "01110000009"),
        (10, "Salma Hassan", "01110000010"),
        (11, "Omar Mahmoud", "01110000011"),
        (12, "Mai Ashraf", "01110000012"),
        (13, "Hany Mohamed", "01110000013"),
        (14, "Rania Ali", "01110000014"),
        (15, "Tarek Samir", "01110000015")
    ]

    donations = [
        (1, 1, 500, "2026-10-01"),
        (2, 2, 300, "2026-10-02"),
        (3, 3, 1000, "2026-10-03"),
        (4, 4, 250, "2026-10-04"),
        (5, 5, 700, "2026-10-05"),
        (6, 6, 400, "2026-10-06"),
        (7, 7, 600, "2026-10-07"),
        (8, 8, 350, "2026-10-08"),
        (9, 9, 800, "2026-10-09"),
        (10, 10, 450, "2026-10-10"),
        (11, 11, 900, "2026-10-11"),
        (12, 12, 550, "2026-10-12"),
        (13, 13, 300, "2026-10-13"),
        (14, 14, 750, "2026-10-14"),
        (15, 15, 1000, "2026-10-15"),
        (16, 1, 200, "2026-10-16"),
        (17, 2, 650, "2026-10-17"),
        (18, 3, 400, "2026-10-18"),
        (19, 4, 500, "2026-10-19"),
        (20, 5, 350, "2026-10-20"),
        (21, 6, 800, "2026-10-21"),
        (22, 7, 450, "2026-10-22"),
        (23, 8, 600, "2026-10-23"),
        (24, 9, 300, "2026-10-24"),
        (25, 10, 900, "2026-10-25"),
        (26, 11, 250, "2026-10-26"),
        (27, 12, 700, "2026-10-27"),
        (28, 13, 400, "2026-10-28"),
        (29, 14, 550, "2026-10-29"),
        (30, 15, 1000, "2026-10-30")
    ]

    conn = connect_db()
    cursor = conn.cursor()

    cursor.executemany(
        "INSERT OR IGNORE INTO employees VALUES (?, ?, ?, ?)",
        employees
    )

    cursor.executemany(
        "INSERT OR IGNORE INTO children VALUES (?, ?, ?, ?, ?, ?)",
        children
    )

    cursor.executemany(
        "INSERT OR IGNORE INTO donors VALUES (?, ?, ?)",
        donors
    )

    cursor.executemany(
        "INSERT OR IGNORE INTO donations VALUES (?, ?, ?, ?)",
        donations
    )

    conn.commit()
    conn.close()


# =====================================
# GENERAL DATABASE FUNCTIONS
# =====================================

def insert_data(query, values):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(query, values)
    new_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return new_id


def get_all_data(query):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(query)
    data = cursor.fetchall()

    conn.close()
    return data


def get_one_data(query, value):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(query, (value,))
    data = cursor.fetchone()

    conn.close()
    return data


def change_data(query, values):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(query, values)
    affected_rows = cursor.rowcount

    conn.commit()
    conn.close()

    return affected_rows


# =====================================
# EMPLOYEES FUNCTIONS
# =====================================

def add_employee(name, phone, job_title):
    return insert_data(
        """INSERT INTO employees (name, phone, job_title)
           VALUES (?, ?, ?)""",
        (name, phone, job_title)
    )


def get_employees():
    return get_all_data("SELECT * FROM employees")


def get_employee(employee_id):
    return get_one_data(
        "SELECT * FROM employees WHERE employee_id = ?",
        employee_id
    )


def update_employee(employee_id, name, phone, job_title):
    return change_data(
        """UPDATE employees
           SET name = ?, phone = ?, job_title = ?
           WHERE employee_id = ?""",
        (name, phone, job_title, employee_id)
    )


def delete_employee(employee_id):
    return change_data(
        "DELETE FROM employees WHERE employee_id = ?",
        (employee_id,)
    )


# =====================================
# CHILDREN FUNCTIONS
# =====================================

def add_child(name, age, gender, room_num, employee_id):
    return insert_data(
        """INSERT INTO children
           (name, age, gender, room_num, employee_id)
           VALUES (?, ?, ?, ?, ?)""",
        (name, age, gender, room_num, employee_id)
    )


def get_children():
    return get_all_data("SELECT * FROM children")


def get_child(child_id):
    return get_one_data(
        "SELECT * FROM children WHERE child_id = ?",
        child_id
    )


def update_child(child_id, name, age, gender, room_num, employee_id):
    return change_data(
        """UPDATE children
           SET name = ?, age = ?, gender = ?,
               room_num = ?, employee_id = ?
           WHERE child_id = ?""",
        (name, age, gender, room_num, employee_id, child_id)
    )


def delete_child(child_id):
    return change_data(
        "DELETE FROM children WHERE child_id = ?",
        (child_id,)
    )


# =====================================
# DONORS FUNCTIONS
# =====================================

def add_donor(name, phone):
    return insert_data(
        """INSERT INTO donors (name, phone)
           VALUES (?, ?)""",
        (name, phone)
    )


def get_donors():
    return get_all_data("SELECT * FROM donors")


def get_donor(donor_id):
    return get_one_data(
        "SELECT * FROM donors WHERE donor_id = ?",
        donor_id
    )


def update_donor(donor_id, name, phone):
    return change_data(
        """UPDATE donors
           SET name = ?, phone = ?
           WHERE donor_id = ?""",
        (name, phone, donor_id)
    )


def delete_donor(donor_id):
    return change_data(
        "DELETE FROM donors WHERE donor_id = ?",
        (donor_id,)
    )


# =====================================
# DONATIONS FUNCTIONS
# =====================================

def add_donation(donor_id, amount, donation_date):
    return insert_data(
        """INSERT INTO donations
           (donor_id, amount, donation_date)
           VALUES (?, ?, ?)""",
        (donor_id, amount, donation_date)
    )


def get_donations():
    return get_all_data("SELECT * FROM donations")


def get_donation(donation_id):
    return get_one_data(
        "SELECT * FROM donations WHERE donation_id = ?",
        donation_id
    )


def update_donation(donation_id, donor_id, amount, donation_date):
    return change_data(
        """UPDATE donations
           SET donor_id = ?, amount = ?, donation_date = ?
           WHERE donation_id = ?""",
        (donor_id, amount, donation_date, donation_id)
    )


def delete_donation(donation_id):
    return change_data(
        "DELETE FROM donations WHERE donation_id = ?",
        ( donation_id,)
    )


# =====================================
# INITIALIZE DATABASE
# =====================================

create_tables()
insert_initial_data()

print("CareSync Database is Ready!")