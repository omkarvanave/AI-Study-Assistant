from flask import Flask, render_template, request, redirect, session, jsonify
from database import conn, cursor
from dotenv import load_dotenv
from google import genai
import os
import re
from flask import flash

app = Flask(__name__)

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

app.secret_key = "AIStudyAssistant2026"
# ==========================
# Home
# ==========================
@app.route("/")
def home():
    return render_template("index.html")

# ==========================
# Register
# ==========================
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]

        # Full Name Validation
        if len(name) < 3:
            flash("Full Name must contain at least 3 characters.", "error")
            return render_template("register.html")

        # Email Validation
        email_pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

        if not re.match(email_pattern, email):
            flash("Please enter a valid email address.", "error")
            return render_template("register.html")

        # Password Validation
        if len(password) < 8:
            flash("Password must be at least 8 characters long.", "error")
            return render_template("register.html")

        if not re.search(r"[A-Z]", password):
            flash("Password must contain at least one capital letter.", "error")
            return render_template("register.html")

        if not re.search(r"[a-z]", password):
            flash("Password must contain at least one small letter.", "error")
            return render_template("register.html")

        if not re.search(r"[0-9]", password):
            flash("Password must contain at least one number.", "error")
            return render_template("register.html")

        # Email Exists
        cursor.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        )

        user = cursor.fetchone()

        if user:
            flash("Email already registered.", "error")
            return render_template("register.html")

        # Save User
        cursor.execute(
            "INSERT INTO users(fullname,email,password) VALUES(?,?,?)",
            (name, email, password)
        )

        conn.commit()

        flash("Registration Successful! Please Login.", "success")

        return redirect("/login")

    return render_template("register.html")


# ==========================
# Login
# ==========================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip()
        password = request.form["password"]

        # Email Format Validation
        email_pattern = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

        if not re.match(email_pattern, email):
            flash("Please enter a valid email address.", "error")
            return render_template("login.html")

        # Check Email Exists
        cursor.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        )

        user = cursor.fetchone()

        if not user:
            flash("Email is not registered.", "error")
            return render_template("login.html")

        # Check Password
        if user[3] != password:
            flash("Incorrect password.", "error")
            return render_template("login.html")

        # Login Success
        session["user_id"] = user[0]
        session["user"] = user[1]
        session["email"] = user[2]

        flash("Login Successful!", "success")

        return redirect("/dashboard")

    return render_template("login.html")
# ==========================
# Logout
# ==========================
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# ==========================
# Dashboard
# ==========================
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",
        username=session["user"]
    )


# ==========================
# Notes
# ==========================
@app.route("/notes", methods=["GET", "POST"])
def notes():

    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":

        topic = request.form["topic"]
        note = request.form["note"]

        cursor.execute(
            """
            INSERT INTO notes(user_id,topic,notes)
            VALUES(?,?,?)
            """,
            (
                session["user_id"],
                topic,
                note
            )
        )

        conn.commit()

    cursor.execute(
        """
        SELECT *
        FROM notes
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (
            session["user_id"],
        )
    )

    all_notes = cursor.fetchall()

    return render_template(
        "notes.html",
        notes=all_notes
    )


@app.route("/delete_note/<int:id>")
def delete_note(id):

    if "user_id" not in session:
        return redirect("/login")

    cursor.execute(
        """
        DELETE FROM notes
        WHERE id=? AND user_id=?
        """,
        (
            id,
            session["user_id"]
        )
    )

    conn.commit()

    return redirect("/notes")


# ==========================
# Quiz
# ==========================
@app.route("/quiz")
def quiz():

    if "user_id" not in session:
        return redirect("/login")

    return render_template("quiz.html")


@app.route("/save_quiz", methods=["POST"])
def save_quiz():

    if "user_id" not in session:
        return jsonify({"status":"login required"})

    score = request.form.get("score")
    total = request.form.get("total")
    percentage = request.form.get("percentage")

    cursor.execute(
        """
        INSERT INTO quiz(user_id,score,total,percentage)
        VALUES(?,?,?,?)
        """,
        (
            session["user_id"],
            score,
            total,
            percentage
        )
    )

    conn.commit()

    return {"status":"success"}


# ==========================
# Chat
# ==========================
@app.route("/chat")
def chat():

    if "user_id" not in session:
        return redirect("/login")

    return render_template("chat.html")


# ==========================
# Planner
# ==========================
@app.route("/planner")
def planner():

    if "user_id" not in session:
        return redirect("/login")

    cursor.execute(
        """
        SELECT *
        FROM planner
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (
            session["user_id"],
        )
    )

    tasks = cursor.fetchall()

    return render_template(
        "planner.html",
        tasks=tasks
    )


@app.route("/add_task", methods=["POST"])
def add_task():

    if "user_id" not in session:
        return redirect("/login")

    task = request.form["task"]
    due_date = request.form["due_date"]

    cursor.execute(
        """
        INSERT INTO planner(user_id,task,due_date)
        VALUES(?,?,?)
        """,
        (
            session["user_id"],
            task,
            due_date
        )
    )

    conn.commit()

    return redirect("/planner")


@app.route("/delete_task/<int:id>")
def delete_task(id):

    if "user_id" not in session:
        return redirect("/login")

    cursor.execute(
        """
        DELETE FROM planner
        WHERE id=? AND user_id=?
        """,
        (
            id,
            session["user_id"]
        )
    )

    conn.commit()

    return redirect("/planner")
# ==========================
# Flashcards
# ==========================
@app.route("/flashcards")
def flashcards():

    if "user_id" not in session:
        return redirect("/login")

    cursor.execute(
        """
        SELECT *
        FROM flashcards
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (session["user_id"],)
    )

    cards = cursor.fetchall()

    return render_template(
        "flashcards.html",
        cards=cards
    )


@app.route("/add_flashcard", methods=["POST"])
def add_flashcard():

    if "user_id" not in session:
        return redirect("/login")

    question = request.form["question"]
    answer = request.form["answer"]

    cursor.execute(
        """
        INSERT INTO flashcards(user_id,question,answer)
        VALUES(?,?,?)
        """,
        (
            session["user_id"],
            question,
            answer
        )
    )

    conn.commit()

    return redirect("/flashcards")


@app.route("/delete_flashcard/<int:id>")
def delete_flashcard(id):

    if "user_id" not in session:
        return redirect("/login")

    cursor.execute(
        """
        DELETE FROM flashcards
        WHERE id=? AND user_id=?
        """,
        (
            id,
            session["user_id"]
        )
    )

    conn.commit()

    return redirect("/flashcards")


# ==========================
# Gemini AI Chat
# ==========================
@app.route("/ask", methods=["POST"])
def ask():

    if "user_id" not in session:
        return jsonify({"answer":"Please login first."})

    question = request.form["question"]

    try:

        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=question
        )

        answer = response.text

    except Exception as e:

        error = str(e)
        print(error)

        if "429" in error:
            answer = "⚠️ Daily API quota reached. Please try again after the quota resets."

        elif "503" in error:
            answer = "⚠️ Gemini AI is currently busy. Please try again later."

        elif "401" in error:
            answer = "⚠️ Invalid API Key."

        elif "404" in error:
            answer = "⚠️ Model not found."

        elif "11001" in error:
            answer = "⚠️ Internet connection error."

        else:
            answer = "⚠️ " + error

    cursor.execute(
        """
        INSERT INTO chat(user_id,question,answer)
        VALUES(?,?,?)
        """,
        (
            session["user_id"],
            question,
            answer
        )
    )

    conn.commit()

    return jsonify({
        "answer": answer
    })


# ==========================
# Chat History
# ==========================
@app.route("/chat_history")
def chat_history():

    if "user_id" not in session:
        return redirect("/login")

    cursor.execute(
        """
        SELECT id,question,answer
        FROM chat
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (session["user_id"],)
    )

    chats = cursor.fetchall()

    return render_template(
        "chat_history.html",
        chats=chats
    )


@app.route("/delete_chat/<int:id>")
def delete_chat(id):

    if "user_id" not in session:
        return redirect("/login")

    cursor.execute(
        """
        DELETE FROM chat
        WHERE id=? AND user_id=?
        """,
        (
            id,
            session["user_id"]
        )
    )

    conn.commit()

    return redirect("/chat_history")


# ==========================
# Profile
# ==========================
@app.route("/profile")
def profile():

    if "user_id" not in session:
        return redirect("/login")

    cursor.execute(
        """
        SELECT fullname,email
        FROM users
        WHERE id=?
        """,
        (session["user_id"],)
    )

    user = cursor.fetchone()

    cursor.execute(
        "SELECT COUNT(*) FROM notes WHERE user_id=?",
        (session["user_id"],)
    )
    notes = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM flashcards WHERE user_id=?",
        (session["user_id"],)
    )
    flashcards = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM quiz WHERE user_id=?",
        (session["user_id"],)
    )
    quiz = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM chat WHERE user_id=?",
        (session["user_id"],)
    )
    chats = cursor.fetchone()[0]

    cursor.execute(
        "SELECT COUNT(*) FROM planner WHERE user_id=?",
        (session["user_id"],)
    )
    tasks = cursor.fetchone()[0]

    return render_template(
        "profile.html",
        user=user,
        notes=notes,
        flashcards=flashcards,
        quiz=quiz,
        chats=chats,
        tasks=tasks
    )


# ==========================
# Run
# ==========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)