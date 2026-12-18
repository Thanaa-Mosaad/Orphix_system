from pathlib import Path
import sys
import sqlite3

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "backend file" / "database"

sys.path.insert(0, str(DATABASE_DIR))

from db import add_user, get_user_by_email

DB_PATH = DATABASE_DIR / "orphan.db"

ADMIN_NAME = "System Administrator"
ADMIN_EMAIL = "admin@orphix.com"
ADMIN_PASSWORD = "Orphix@2026!"

# 1. Create an employee record for the administrator
conn = sqlite3.connect(DB_PATH)

employee = conn.execute(
    "SELECT employee_id FROM employees WHERE name = ?",
    (ADMIN_NAME,)
).fetchone()

if employee is None:
    conn.execute(
        """
        INSERT INTO employees (name, phone, job_title)
        VALUES (?, ?, ?)
        """,
        (ADMIN_NAME, "", "Administrator")
    )
    conn.commit()

conn.close()

# 2. Create the administrator login account
existing_user = get_user_by_email(ADMIN_EMAIL)

if existing_user:
    print("Admin account already exists.")

else:
    add_user(
        ADMIN_NAME,
        ADMIN_EMAIL,
        ADMIN_PASSWORD,
        ADMIN_PASSWORD,
        "admin",
        1
    )

    print("Admin account created successfully!")

print("Email:", ADMIN_EMAIL)
print("Password:", ADMIN_PASSWORD)