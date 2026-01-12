from flask import Flask, render_template, request, jsonify, redirect, session
import sqlite3, os
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "final_year_secret_key"
DATABASE = "todo.db"

# ---------- DB ----------
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists(DATABASE):
        with get_db() as db:
            db.executescript("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT,
                profile_image TEXT DEFAULT ''
            );

            CREATE TABLE tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                completed INTEGER DEFAULT 0,
                priority TEXT DEFAULT 'Medium',
                due_datetime TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER
            );
            """)
            db.commit()

# ---------- AUTH ----------
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        u = request.form["username"]
        p = generate_password_hash(request.form["password"])
        try:
            with get_db() as db:
                db.execute("INSERT INTO users VALUES (NULL,?,?,?)",(u,p,''))
                db.commit()
            return redirect("/login")
        except:
            return "Username already exists!"
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username=?",(u,)).fetchone()
        if user and check_password_hash(user["password"], p):
            session["user_id"] = user["id"]
            return redirect("/")
        else:
            return "Invalid Credentials!"
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------- PROFILE ----------
@app.route("/profile", methods=["GET","POST"])
def profile():
    if "user_id" not in session:
        return redirect("/login")

    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id=?",(session["user_id"],)).fetchone()

    if request.method == "POST":
        new_username = request.form["username"]
        db.execute("UPDATE users SET username=? WHERE id=?",(new_username, session["user_id"]))
        db.commit()
        return redirect("/profile")

    return render_template("profile.html", user=user)

# ---------- DASHBOARD ----------
@app.route("/")
def index():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("index.html")

# ---------- TASKS API ----------
@app.route("/tasks", methods=["GET","POST"])
def tasks():
    if "user_id" not in session:
        return jsonify([])

    if request.method == "POST":
        data = request.get_json()
        with get_db() as db:
            db.execute("""
                INSERT INTO tasks (title, due_datetime, priority, user_id)
                VALUES (?,?,?,?)
            """,(data["title"], data.get("due",""), data.get("priority","Medium"), session["user_id"]))
            db.commit()
        return jsonify({"status":"added"})

    with get_db() as db:
        rows = db.execute("""
            SELECT * FROM tasks
            WHERE user_id=?
            ORDER BY datetime(created_at) DESC
        """,(session["user_id"],)).fetchall()

    return jsonify([dict(r) for r in rows])

@app.route("/tasks/<int:id>", methods=["PUT","DELETE"])
def update_task(id):
    with get_db() as db:
        if request.method == "PUT":
            data = request.get_json()
            db.execute("""
                UPDATE tasks
                SET title=?, completed=?, priority=?
                WHERE id=?
            """, (data.get("title"), int(data.get("completed",0)), data.get("priority","Medium"), id))
        else:  # DELETE
            db.execute("DELETE FROM tasks WHERE id=?", (id,))
        db.commit()
    return jsonify({"status":"ok"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, use_reloader=False)
