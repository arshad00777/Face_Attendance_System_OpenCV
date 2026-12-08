from datetime import datetime
import csv
from database import connect,ROOT

def mark(student_id):
    now=datetime.now()
    with connect() as db:
        if not db.execute('SELECT id FROM students WHERE id=?',(student_id,)).fetchone(): return False
        cur=db.execute('INSERT OR IGNORE INTO attendance VALUES(?,?,?)',(student_id,now.date().isoformat(),now.strftime('%H:%M:%S')))
        rows=db.execute('SELECT a.student_id,s.name,a.day,a.time FROM attendance a JOIN students s ON s.id=a.student_id ORDER BY a.day DESC,a.time DESC').fetchall()
        with open(ROOT/'attendance/attendance.csv','w',newline='',encoding='utf-8') as f:
            w=csv.writer(f); w.writerow(['Student ID','Name','Date','Time']); w.writerows(rows)
        return cur.rowcount==1
