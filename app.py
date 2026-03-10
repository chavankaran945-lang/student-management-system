from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
import os
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = os.urandom(24)

# ---------------- DATABASE INIT ---------------- #
def init_db():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    # Students table without AUTOINCREMENT
    cur.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        roll_no TEXT UNIQUE NOT NULL,
        course TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        email TEXT,
        phone TEXT,
        address TEXT,
        admission_date TEXT
    )
    """)

    # Users table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    hashed_password = generate_password_hash("admin123")
    cur.execute("INSERT OR IGNORE INTO users (id, username, password) VALUES (1,'admin',?)",
                (hashed_password,))

    conn.commit()
    conn.close()

init_db()

# ---------------- LOGIN REQUIRED ---------------- #
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            return redirect("/")
        return f(*args, **kwargs)
    return decorated

# ---------------- ROUTES ---------------- #

@app.route("/", methods=["GET","POST"])
def login():
    if request.method=="POST":
        username = request.form["username"]
        password = request.form["password"]
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cur.fetchone()
        conn.close()
        if user and check_password_hash(user[2], password):
            session["user"] = username
            return redirect("/dashboard")
        else:
            flash("Invalid Login")
    return render_template("login.html")

@app.route("/dashboard")
@login_required
def dashboard():
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM students")
    total = cur.fetchone()[0]
    conn.close()
    return render_template("dashboard.html", total=total)

@app.route("/add", methods=["GET","POST"])
@login_required
def add():
    if request.method=="POST":
        name = request.form["name"]
        roll = request.form["roll"]
        course = request.form["course"]
        age = request.form["age"]
        gender = request.form["gender"]
        email = request.form["email"]
        phone = request.form["phone"]
        address = request.form["address"]
        admission_date = request.form["admission_date"]
        conn = sqlite3.connect("database.db")
        cur = conn.cursor()
        try:
            cur.execute("""INSERT INTO students (name,roll_no,course,age,gender,email,phone,address,admission_date)
                        VALUES (?,?,?,?,?,?,?,?,?)""",
                        (name,roll,course,age,gender,email,phone,address,admission_date))
            conn.commit()
            flash("Student Added Successfully")
        except sqlite3.IntegrityError:
            flash("Roll Number Already Exists")
        conn.close()
        return redirect("/view")
    return render_template("add.html")

@app.route("/view")
@login_required
def view():
    search = request.args.get("search")
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    if search:
        cur.execute("SELECT * FROM students WHERE name LIKE ?", ('%'+search+'%',))
    else:
        cur.execute("SELECT * FROM students")
    students = cur.fetchall()
    conn.close()
    return render_template("view.html", students=students)

@app.route("/edit/<int:id>", methods=["GET","POST"])
@login_required
def edit(id):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    if request.method=="POST":
        name = request.form["name"]
        roll = request.form["roll"]
        course = request.form["course"]
        age = request.form["age"]
        gender = request.form["gender"]
        email = request.form["email"]
        phone = request.form["phone"]
        address = request.form["address"]
        admission_date = request.form["admission_date"]
        cur.execute("""UPDATE students SET name=?,roll_no=?,course=?,age=?,gender=?,email=?,phone=?,address=?,admission_date=? WHERE id=?""",
                    (name,roll,course,age,gender,email,phone,address,admission_date,id))
        conn.commit()
        conn.close()
        flash("Student Updated Successfully")
        return redirect("/view")
    cur.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cur.fetchone()
    conn.close()
    return render_template("edit.html", student=student)

@app.route("/delete/<int:id>")
@login_required
def delete(id):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash("Student Deleted Successfully")
    return redirect("/view")

@app.route("/logout")
@login_required
def logout():
    session.pop("user", None)
    return redirect("/")

# ---------------- RUN ---------------- #
if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)



