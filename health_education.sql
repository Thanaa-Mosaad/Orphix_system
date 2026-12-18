CREATE TABLE health (
    health_id INTEGER PRIMARY KEY AUTOINCREMENT,
    child_id INTEGER NOT NULL,
    chronic_diseases  TEXT,
    checkup_date TEXT,
    FOREIGN KEY (child_id)
        REFERENCES children(child_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
)
CREATE TABLE education (
    education_id INTEGER PRIMARY KEY AUTOINCREMENT,
    child_id INTEGER NOT NULL,
    school_name TEXT,
    academic_year TEXT,
    academic_level TEXT,
    FOREIGN KEY (child_id)
        REFERENCES children(child_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
)