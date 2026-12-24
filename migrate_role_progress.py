import sqlite3

connection = sqlite3.connect("placement_coach.db")
cursor = connection.cursor()

columns = [
    row[1]
    for row in cursor.execute(
        "PRAGMA table_info(roadmap_progress)"
    ).fetchall()
]

if "target_role" not in columns:
    cursor.execute(
        "ALTER TABLE roadmap_progress ADD COLUMN target_role VARCHAR(100)"
    )

cursor.execute("""
    UPDATE roadmap_progress
    SET target_role = (
        SELECT target_role
        FROM students
        WHERE students.id = roadmap_progress.student_id
    )
    WHERE target_role IS NULL OR target_role = ''
""")

connection.commit()

print("Role-specific progress migration completed.")
print("Progress records:", cursor.execute(
    "SELECT COUNT(*) FROM roadmap_progress"
).fetchone()[0])

connection.close()
