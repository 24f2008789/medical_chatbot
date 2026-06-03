import sqlite3

medical_conn = sqlite3.connect(
    "medical_chatbot.db",
    check_same_thread=False
)

medical_cursor = medical_conn.cursor()

# Medical Conditions
medical_cursor.execute("""
CREATE TABLE IF NOT EXISTS medical_conditions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    condition_name TEXT UNIQUE
)
""")

# Medications
medical_cursor.execute("""
CREATE TABLE IF NOT EXISTS medications(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medication_name TEXT,
    dosage TEXT
)
""")

medical_conn.commit()

print("Tables Created")