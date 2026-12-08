import sqlite3
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def connect():
    db=sqlite3.connect(ROOT/'attendance.db'); db.row_factory=sqlite3.Row
    return db

def init():
    with connect() as db:
        db.executescript('CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, name TEXT NOT NULL, class TEXT NOT NULL); CREATE TABLE IF NOT EXISTS attendance(student_id INTEGER, day TEXT, time TEXT, PRIMARY KEY(student_id,day), FOREIGN KEY(student_id) REFERENCES students(id));')
