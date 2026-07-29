from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "taskmanager123"

DATABASE = "Database/task.db"


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- LOGIN ---------------- #

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        ).fetchone()

        conn.close()

        if user:
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            return redirect("/dashboard")

        return "Invalid Email or Password"

    return render_template("login.html")


# ---------------- REGISTER ---------------- #

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()

        try:
            conn.execute(
                "INSERT INTO users(name,email,password) VALUES(?,?,?)",
                (name, email, password)
            )
            conn.commit()

        except:
            conn.close()
            return "Email already exists."

        conn.close()

        return redirect("/")

    return render_template("register.html")


# ---------------- DASHBOARD ---------------- #

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/")

    conn = get_connection()

    tasks = conn.execute(
        "SELECT * FROM tasks WHERE user_id=? ORDER BY id DESC",
        (session["user_id"],)
    ).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        username=session["name"],
        tasks=tasks
    )


# ---------------- ADD TASK ---------------- #

@app.route("/add_task", methods=["POST"])
def add_task():

    if "user_id" not in session:
        return redirect("/")

    conn = get_connection()

    conn.execute(
        """
        INSERT INTO tasks
        (user_id,title,description,priority,due_date,status)
        VALUES(?,?,?,?,?,?)
        """,
        (
            session["user_id"],
            request.form["title"],
            request.form["description"],
            request.form["priority"],
            request.form["due_date"],
            "Pending"
        )
    )

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# ---------------- EDIT TASK ---------------- #

@app.route("/edit_task/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):

    if "user_id" not in session:
        return redirect("/")

    conn = get_connection()

    if request.method == "POST":

        conn.execute(
            """
            UPDATE tasks
            SET title=?,
                description=?,
                priority=?,
                due_date=?
            WHERE id=? AND user_id=?
            """,
            (
                request.form["title"],
                request.form["description"],
                request.form["priority"],
                request.form["due_date"],
                task_id,
                session["user_id"]
            )
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    task = conn.execute(
        "SELECT * FROM tasks WHERE id=? AND user_id=?",
        (task_id, session["user_id"])
    ).fetchone()

    conn.close()

    return render_template("edit_task.html", task=task)


# ---------------- COMPLETE TASK ---------------- #

@app.route("/complete_task/<int:task_id>")
def complete_task(task_id):

    if "user_id" not in session:
        return redirect("/")

    conn = get_connection()

    conn.execute(
        "UPDATE tasks SET status='Completed' WHERE id=? AND user_id=?",
        (task_id, session["user_id"])
    )

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# ---------------- DELETE TASK ---------------- #

@app.route("/delete_task/<int:task_id>")
def delete_task(task_id):

    if "user_id" not in session:
        return redirect("/")

    conn = get_connection()

    conn.execute(
        "DELETE FROM tasks WHERE id=? AND user_id=?",
        (task_id, session["user_id"])
    )

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# ---------------- PROFILE ---------------- #

@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect("/")

    conn = get_connection()

    total = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id=?",
        (session["user_id"],)
    ).fetchone()[0]

    completed = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE user_id=? AND status='Completed'",
        (session["user_id"],)
    ).fetchone()[0]

    pending = total - completed

    conn.close()

    return render_template(
        "profile.html",
        username=session["name"],
        total=total,
        completed=completed,
        pending=pending
    )


# ---------------- LOGOUT ---------------- #

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
