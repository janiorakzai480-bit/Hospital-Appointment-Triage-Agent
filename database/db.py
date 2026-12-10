"""SQLite persistence for the hospital appointment demo."""
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(__import__('os').environ.get('HOSPITAL_DB_PATH', ROOT / 'hospital.db'))

DOCTORS = [
('D001','Dr. Ahmed','General Medicine'),('D002','Dr. Sara','Dermatology'),
('D003','Dr. Usman','Cardiology'),('D004','Dr. Ayesha','Neurology'),
('D005','Dr. Umar','Pediatrics'),('D006','Dr. Fatima','Gynecology'),
('D007','Dr. Bilal','Orthopedics'),('D008','Dr. Zainab','ENT (Ear, Nose, Throat)'),
('D009','Dr. Hassan','Ophthalmology (Eye)'),('D010','Dr. Maryam','General Medicine'),
('D011','Dr. Ali','Cardiology'),('D012','Dr. Hira','Dermatology'),
('D013','Dr. Kamran','Gastroenterology'),('D014','Dr. Sana','Psychiatry'),
('D015','Dr. Tariq','Pulmonology (Lungs)'),('D016','Dr. Nadia','Endocrinology'),
('D017','Dr. Faisal','Urology'),('D018','Dr. Sadia','Pediatrics'),
('D019','Dr. Waleed','Orthopedics'),('D020','Dr. Amina','Neurology')]

SCHEMA = """
CREATE TABLE IF NOT EXISTS doctors (
 doctor_id TEXT PRIMARY KEY, doctor_name TEXT NOT NULL, department TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS patients (
 patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
 patient_name TEXT NOT NULL CHECK(length(trim(patient_name)) BETWEEN 2 AND 100),
 age INTEGER CHECK(age IS NULL OR age BETWEEN 0 AND 120),
 contact TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS appointments (
 appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
 patient_id INTEGER NOT NULL REFERENCES patients(patient_id),
 doctor_id TEXT NOT NULL REFERENCES doctors(doctor_id),
 appointment_date TEXT NOT NULL,
 appointment_time TEXT NOT NULL,
 urgency TEXT NOT NULL DEFAULT 'ROUTINE' CHECK(urgency IN ('ROUTINE','URGENT')),
 status TEXT NOT NULL DEFAULT 'Booked' CHECK(status IN ('Booked','Confirmed','Completed','Cancelled')),
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX IF NOT EXISTS unique_active_doctor_slot
 ON appointments(doctor_id, appointment_date, appointment_time)
 WHERE status <> 'Cancelled';
"""

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=15, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys=ON')
    con.execute('PRAGMA journal_mode=WAL')
    return con

def initialize():
    with connect() as con:
        con.executescript(SCHEMA)
        con.executemany('INSERT OR IGNORE INTO doctors VALUES (?,?,?)', DOCTORS)

if __name__ == '__main__':
    initialize()
    print(f'Database initialized at: {DB_PATH}')


def register_patient(patient_name, age=None, contact=None):
    """Register a patient and return the new patient ID."""

    patient_name = patient_name.strip()

    if not 2 <= len(patient_name) <= 100:
        raise ValueError("Patient name must contain 2 to 100 characters.")

    if age is not None and not 0 <= int(age) <= 120:
        raise ValueError("Age must be between 0 and 120.")

    with connect() as con:
        cursor = con.execute(
            """
            INSERT INTO patients (patient_name, age, contact)
            VALUES (?, ?, ?)
            """,
            (patient_name, age, contact)
        )

        return cursor.lastrowid


def book_appointment(patient_id, doctor_id, appointment_date,
                     appointment_time, urgency="ROUTINE"):
    """Book an appointment after validating patient, doctor and slot."""

    from datetime import datetime

    try:
        datetime.strptime(appointment_date, "%Y-%m-%d")
        datetime.strptime(appointment_time, "%H:%M")
    except ValueError:
        raise ValueError("Use date YYYY-MM-DD and time HH:MM.")

    urgency = urgency.upper()

    if urgency not in ("ROUTINE", "URGENT"):
        raise ValueError("Urgency must be ROUTINE or URGENT.")

    with connect() as con:

        patient = con.execute(
            "SELECT patient_id FROM patients WHERE patient_id = ?",
            (patient_id,)
        ).fetchone()

        if patient is None:
            raise ValueError("Patient does not exist.")

        doctor = con.execute(
            "SELECT doctor_id FROM doctors WHERE doctor_id = ?",
            (doctor_id,)
        ).fetchone()

        if doctor is None:
            raise ValueError("Doctor does not exist.")

        existing = con.execute(
            """
            SELECT appointment_id
            FROM appointments
            WHERE doctor_id = ?
              AND appointment_date = ?
              AND appointment_time = ?
              AND status <> 'Cancelled'
            """,
            (doctor_id, appointment_date, appointment_time)
        ).fetchone()

        if existing:
            raise ValueError("This doctor's time slot is already booked.")

        cursor = con.execute(
            """
            INSERT INTO appointments
            (patient_id, doctor_id, appointment_date,
             appointment_time, urgency)
            VALUES (?, ?, ?, ?, ?)
            """,
            (patient_id, doctor_id, appointment_date,
             appointment_time, urgency)
        )

        return cursor.lastrowid


def cancel_appointment(appointment_id):
    """Cancel an existing appointment."""

    with connect() as con:

        appointment = con.execute(
            """
            SELECT status
            FROM appointments
            WHERE appointment_id = ?
            """,
            (appointment_id,)
        ).fetchone()

        if appointment is None:
            raise ValueError("Appointment does not exist.")

        if appointment["status"] == "Cancelled":
            raise ValueError("Appointment is already cancelled.")

        con.execute(
            """
            UPDATE appointments
            SET status = 'Cancelled'
            WHERE appointment_id = ?
            """,
            (appointment_id,)
        )

        return True


def get_appointments():
    """Return appointments with patient and doctor details."""

    with connect() as con:
        rows = con.execute(
            """
            SELECT
                a.appointment_id,
                p.patient_name,
                p.age,
                d.doctor_name,
                d.department,
                a.appointment_date,
                a.appointment_time,
                a.urgency,
                a.status
            FROM appointments a
            JOIN patients p ON a.patient_id = p.patient_id
            JOIN doctors d ON a.doctor_id = d.doctor_id
            ORDER BY a.appointment_date, a.appointment_time
            """
        ).fetchall()

        return [dict(row) for row in rows]
