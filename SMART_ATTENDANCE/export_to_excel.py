import sqlite3
from openpyxl import Workbook

def export():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT name, reg_no, date, time FROM attendance")
    rows = cursor.fetchall()

    wb = Workbook()
    ws = wb.active
    ws.title = "Attendance"

    ws.append(["Name", "Reg No", "Date", "Time"])

    for row in rows:
        ws.append(row)

    wb.save("attendance.xlsx")
    conn.close()

    print("Attendance exported!")