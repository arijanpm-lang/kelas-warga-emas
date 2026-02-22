from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import date

app = Flask(__name__)
app.secret_key = "kunci_rahsia"

ADMIN_PASSWORD = "admin123"

# ================= DATABASE =================
def get_db():
    return sqlite3.connect("database.db")

with get_db() as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS pendaftaran (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT,
            umur INTEGER,
            jantina TEXT,
            kelas TEXT,
            kesihatan TEXT,
            penjaga TEXT,
            telefon TEXT
        )
    """)
    db.execute("""
        CREATE TABLE IF NOT EXISTS kehadiran (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pelajar_id INTEGER,
            tarikh TEXT,
            status TEXT
        )
    """)

# ================= LOGIN =================
@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("admin"):
        return redirect("/menu")

    if request.method == "POST":
        if request.form["password"] == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect("/menu")
        else:
            return render_template("login.html", error="Kata laluan salah")

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ================= MENU =================
@app.route("/menu")
def menu():
    if not session.get("admin"):
        return redirect("/login")
    return render_template("menu.html")

# ================= PENDAFTARAN =================
@app.route("/", methods=["GET", "POST"])
def daftar():
    if request.method == "POST":
        umur = int(request.form["umur"])
        if umur < 60:
            return "Pendaftaran hanya untuk umur 60 tahun ke atas"

        data = (
            request.form["nama"],
            umur,
            request.form["jantina"],
            request.form["kelas"],
            request.form["kesihatan"],
            request.form["penjaga"],
            request.form["telefon"]
        )

        with get_db() as db:
            db.execute("""
                INSERT INTO pendaftaran
                (nama, umur, jantina, kelas, kesihatan, penjaga, telefon)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, data)

        return redirect("/login")

    return render_template("daftar.html")

# ================= SENARAI =================
@app.route("/senarai")
def senarai():
    if not session.get("admin"):
        return redirect("/login")

    with get_db() as db:
        data = db.execute("SELECT * FROM pendaftaran").fetchall()

    return render_template("senarai.html", data=data)

# ================= KEHADIRAN =================
@app.route("/kehadiran", methods=["GET", "POST"])
def kehadiran():
    if not session.get("admin"):
        return redirect("/login")

    hari_ini = date.today().isoformat()

    with get_db() as db:
        pelajar = db.execute(
            "SELECT id, nama FROM pendaftaran"
        ).fetchall()

    if request.method == "POST":
        with get_db() as db:
            for p in pelajar:
                status = request.form.get(f"hadir_{p[0]}")
                if status:
                    db.execute("""
                        INSERT INTO kehadiran (pelajar_id, tarikh, status)
                        VALUES (?, ?, ?)
                    """, (p[0], hari_ini, status))
        return redirect("/menu")

    return render_template(
        "kehadiran.html",
        pelajar=pelajar,
        tarikh=hari_ini
    )

# ================= RUN =================
if __name__ == "__main__":
    app.run()