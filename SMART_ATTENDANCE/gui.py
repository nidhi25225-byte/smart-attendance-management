import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import cv2
import face_recognition
import os
import numpy as np
from datetime import datetime
import sqlite3
import atexit

from database import (
    create_tables,
    get_student,
    mark_attendance,
    check_user
)
from export_to_excel import export

# AUTO EXPORT
atexit.register(export)

# INIT DB
create_tables()

# LOAD IMAGES
path = 'images'
images = []
classNames = []

for cl in os.listdir(path):
    img = cv2.imread(f'{path}/{cl}')
    if img is not None:
        images.append(img)
        classNames.append(os.path.splitext(cl)[0].lower())

def findEncodings(images):
    encodeList = []
    for img in images:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        encodes = face_recognition.face_encodings(img)
        if len(encodes) > 0:
            encodeList.append(encodes[0])
    return encodeList

encodeListKnown = findEncodings(images)

# -------- LOGIN --------
login = tk.Tk()
login.title("Login")
login.geometry("350x250")

tk.Label(login, text="Login", font=("Arial", 18)).pack(pady=10)

tk.Label(login, text="Username").pack()
entry_user = tk.Entry(login)
entry_user.pack()

tk.Label(login, text="Password").pack()
entry_pass = tk.Entry(login, show="*")
entry_pass.pack()

def start_main():
    login.destroy()
    open_main()

def login_check():
    user = check_user(entry_user.get(), entry_pass.get())
    if user:
        start_main()
    else:
        messagebox.showerror("Error", "Invalid Login")

tk.Button(login, text="Login", command=login_check).pack(pady=10)

# -------- MAIN APP --------
def open_main():
    root = tk.Tk()
    root.title("Smart Attendance System")
    root.geometry("900x700")

    tk.Label(root, text="Smart Attendance System", font=("Arial", 20)).pack()

    camera_label = tk.Label(root)
    camera_label.pack()

    status = tk.Label(root, text="")
    status.pack()

    frame = tk.Frame(root)
    frame.pack()

    tree = ttk.Treeview(frame, columns=("Name","Reg","Time"), show='headings')
    for col in ("Name","Reg","Time"):
        tree.heading(col, text=col)
        tree.column(col, width=150)
    tree.pack()

    def load():
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("SELECT name,reg_no,time FROM attendance")
        for i in tree.get_children():
            tree.delete(i)
        for r in cur.fetchall():
            tree.insert("", tk.END, values=r)
        conn.close()

    def logout():
        root.destroy()
        import gui

    tk.Button(root, text="Logout", command=logout).pack()

    cap = None

    def start_cam():
        nonlocal cap
        cap = cv2.VideoCapture(0)
        update()

    def update():
        nonlocal cap
        if cap:
            ret, frame = cap.read()
            if ret:
                small = cv2.resize(frame,(0,0),None,0.25,0.25)
                small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

                faces = face_recognition.face_locations(small)
                encodes = face_recognition.face_encodings(small, faces)

                for enc, loc in zip(encodes, faces):
                    matches = face_recognition.compare_faces(encodeListKnown, enc)
                    faceDis = face_recognition.face_distance(encodeListKnown, enc)
                    idx = np.argmin(faceDis)

                    color = (0,255,0)

                    if matches[idx]:
                        name = classNames[idx]
                        student = get_student(name)

                        if student:
                            reg = student[2]
                            now = datetime.now()
                            date = now.strftime('%d-%m-%Y')
                            time = now.strftime('%H:%M:%S')

                            res = mark_attendance(name.upper(), reg, date, time)

                            status.config(text=f"{name.upper()} ({reg}) - {res}")
                            load()
                            root.after(3000, lambda: status.config(text=""))

                            text = f"{name.upper()} ({reg})"
                        else:
                            text = "NOT REGISTERED"
                            color = (0,0,255)
                    else:
                        text = "UNKNOWN"
                        color = (0,0,255)

                    y1,x2,y2,x1 = loc
                    y1,x2,y2,x1 = y1*4,x2*4,y2*4,x1*4

                    cv2.rectangle(frame,(x1,y1),(x2,y2),color,2)
                    cv2.putText(frame,text,(x1,y2+20),
                                cv2.FONT_HERSHEY_SIMPLEX,0.7,color,2)

                img = ImageTk.PhotoImage(Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)))
                camera_label.imgtk = img
                camera_label.configure(image=img)

        root.after(30, update)

    root.after(1000, start_cam)
    load()
    root.mainloop()

login.mainloop()