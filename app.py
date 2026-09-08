from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session,
    jsonify,
    flash
)

from database import conn, cursor
from dotenv import load_dotenv
from google import genai

import os
import re


# ============================================================
# APP CONFIGURATION
# ============================================================

load_dotenv()

app = Flask(__name__)

app.secret_key = "AIStudyAssistant2026"


# ============================================================
# GEMINI AI CONFIGURATION
# ============================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Fast model by default
# You can change it in .env if required.
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

client = None

if GEMINI_API_KEY:
    try:
        client = genai.Client(
            api_key=GEMINI_API_KEY
        )

        print("================================")
        print("Gemini AI: CONNECTED")
        print("Model:", GEMINI_MODEL)
        print("================================")

    except Exception as e:
        print("Gemini Client Error:", e)

else:
    print("================================")
    print("WARNING: GEMINI_API_KEY NOT FOUND")
    print("Check your .env file")
    print("================================")


# ============================================================
# DATABASE TABLES
# ============================================================

def create_tables():

    try:

        # USERS
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fullname TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        # NOTES
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                topic TEXT NOT NULL,
                notes TEXT NOT NULL
            )
        """)

        # QUIZ
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quiz(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                score INTEGER,
                total INTEGER,
                percentage REAL
            )
        """)

        # CHAT
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                question TEXT NOT NULL,
                answer TEXT NOT NULL
            )
        """)

        # PLANNER
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS planner(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                task TEXT NOT NULL,
                due_date TEXT NOT NULL
            )
        """)

        # FLASHCARDS
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS flashcards(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                question TEXT NOT NULL,
                answer TEXT NOT NULL
            )
        """)

        conn.commit()

        print("================================")
        print("DATABASE TABLES READY")
        print("================================")

    except Exception as e:

        conn.rollback()

        print("DATABASE TABLE ERROR:")
        print(e)


create_tables()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def valid_email(email):

    pattern = (
        r"^[A-Za-z0-9._%+-]+"
        r"@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    )

    return re.match(pattern, email) is not None


def login_required():

    return "user_id" in session


# ============================================================
# HOME
# ============================================================

@app.route("/")
def home():

    return render_template("index.html")


# ============================================================
# REGISTER
# ============================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        # Supports both name and fullname
        name = (
            request.form.get("name")
            or request.form.get("fullname")
            or ""
        ).strip()

        email = request.form.get(
            "email",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        # NAME
        if len(name) < 3:

            flash(
                "Full Name must contain at least 3 characters.",
                "error"
            )

            return render_template(
                "register.html"
            )

        # EMAIL
        if not valid_email(email):

            flash(
                "Please enter a valid email address.",
                "error"
            )

            return render_template(
                "register.html"
            )

        # PASSWORD
        if len(password) < 8:

            flash(
                "Password must be at least 8 characters long.",
                "error"
            )

            return render_template(
                "register.html"
            )

        if not re.search(
            r"[A-Z]",
            password
        ):

            flash(
                "Password must contain at least one capital letter.",
                "error"
            )

            return render_template(
                "register.html"
            )

        if not re.search(
            r"[a-z]",
            password
        ):

            flash(
                "Password must contain at least one small letter.",
                "error"
            )

            return render_template(
                "register.html"
            )

        if not re.search(
            r"[0-9]",
            password
        ):

            flash(
                "Password must contain at least one number.",
                "error"
            )

            return render_template(
                "register.html"
            )

        try:

            # CHECK EMAIL
            cursor.execute(
                """
                SELECT id
                FROM users
                WHERE email=?
                """,
                (email,)
            )

            existing_user = cursor.fetchone()

            if existing_user:

                flash(
                    "Email already registered.",
                    "error"
                )

                return render_template(
                    "register.html"
                )

            # INSERT USER
            cursor.execute(
                """
                INSERT INTO users(
                    fullname,
                    email,
                    password
                )
                VALUES(?,?,?)
                """,
                (
                    name,
                    email,
                    password
                )
            )

            conn.commit()

            flash(
                "Registration Successful! Please Login.",
                "success"
            )

            return redirect("/login")

        except Exception as e:

            conn.rollback()

            print("REGISTER ERROR:", e)

            flash(
                "Registration failed. Please try again.",
                "error"
            )

            return render_template(
                "register.html"
            )

    return render_template(
        "register.html"
    )


# ============================================================
# LOGIN
# ============================================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get(
            "email",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        if not valid_email(email):

            flash(
                "Please enter a valid email address.",
                "error"
            )

            return render_template(
                "login.html"
            )

        try:

            cursor.execute(
                """
                SELECT
                    id,
                    fullname,
                    email,
                    password
                FROM users
                WHERE email=?
                """,
                (email,)
            )

            user = cursor.fetchone()

            if not user:

                flash(
                    "Email is not registered.",
                    "error"
                )

                return render_template(
                    "login.html"
                )

            if user[3] != password:

                flash(
                    "Incorrect password.",
                    "error"
                )

                return render_template(
                    "login.html"
                )

            # SESSION
            session.clear()

            session["user_id"] = user[0]
            session["user"] = user[1]
            session["email"] = user[2]

            flash(
                "Login Successful!",
                "success"
            )

            return redirect("/dashboard")

        except Exception as e:

            print("LOGIN ERROR:", e)

            flash(
                "Login failed. Please try again.",
                "error"
            )

            return render_template(
                "login.html"
            )

    return render_template(
        "login.html"
    )


# ============================================================
# LOGOUT
# ============================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# ============================================================
# DASHBOARD
# ============================================================

@app.route("/dashboard")
def dashboard():

    if not login_required():

        return redirect("/login")

    return render_template(
        "dashboard.html",
        username=session.get("user", "Student")
    )


# ============================================================
# NOTES
# ============================================================

@app.route("/notes", methods=["GET", "POST"])
def notes():

    if not login_required():

        return redirect("/login")

    # ----------------------------
    # SAVE NOTE
    # ----------------------------

    if request.method == "POST":

        topic = request.form.get(
            "topic",
            ""
        ).strip()

        note = (
            request.form.get("note")
            or request.form.get("notes")
            or ""
        ).strip()

        print("NOTE TOPIC:", topic)
        print("NOTE CONTENT:", note)

        if not topic:

            flash(
                "Please enter subject name.",
                "error"
            )

            return redirect("/notes")

        if not note:

            flash(
                "Please enter your note.",
                "error"
            )

            return redirect("/notes")

        try:

            cursor.execute(
                """
                INSERT INTO notes(
                    user_id,
                    topic,
                    notes
                )
                VALUES(?,?,?)
                """,
                (
                    session["user_id"],
                    topic,
                    note
                )
            )

            conn.commit()

            print("NOTE SAVED SUCCESSFULLY")
            print("NOTE ID:", cursor.lastrowid)

            flash(
                "Note saved successfully!",
                "success"
            )

        except Exception as e:

            conn.rollback()

            print("NOTE SAVE ERROR:")
            print(e)

            flash(
                "Note could not be saved.",
                "error"
            )

        return redirect("/notes")

    # ----------------------------
    # SHOW NOTES
    # ----------------------------

    try:

        cursor.execute(
            """
            SELECT
                id,
                topic,
                notes
            FROM notes
            WHERE user_id=?
            ORDER BY id DESC
            """,
            (
                session["user_id"],
            )
        )

        all_notes = cursor.fetchall()

    except Exception as e:

        print("NOTES LOAD ERROR:", e)

        all_notes = []

    return render_template(
        "notes.html",
        notes=all_notes
    )


# ============================================================
# DELETE NOTE
# ============================================================

@app.route("/delete_note/<int:id>")
def delete_note(id):

    if not login_required():

        return redirect("/login")

    try:

        cursor.execute(
            """
            DELETE FROM notes
            WHERE id=?
            AND user_id=?
            """,
            (
                id,
                session["user_id"]
            )
        )

        conn.commit()

        flash(
            "Note deleted successfully!",
            "success"
        )

    except Exception as e:

        conn.rollback()

        print("DELETE NOTE ERROR:", e)

    return redirect("/notes")


# ============================================================
# QUIZ PAGE
# ============================================================

@app.route("/quiz")
def quiz():

    if not login_required():

        return redirect("/login")

    return render_template(
        "quiz.html"
    )


# ============================================================
# SAVE QUIZ
# ============================================================

@app.route("/save_quiz", methods=["POST"])
def save_quiz():

    if "user_id" not in session:
        return jsonify({
            "status": "error",
            "message": "Login required"
        }), 401

    score = request.form["score"]
    total = request.form["total"]
    percentage = request.form["percentage"]

    cursor.execute("""
        INSERT INTO quiz
        (user_id, score, total, percentage)
        VALUES (?, ?, ?, ?)
    """, (
        session["user_id"],
        score,
        total,
        percentage
    ))

    conn.commit()

    return jsonify({
        "status": "success"
    })

# ============================================================
# AI CHAT PAGE
# ============================================================

@app.route("/chat")
def chat():

    if not login_required():

        return redirect("/login")

    return render_template(
        "chat.html"
    )


# ============================================================
# AI ASK
# ============================================================

@app.route("/ask", methods=["POST"])
def ask():

    # ----------------------------
    # LOGIN CHECK
    # ----------------------------

    if not login_required():

        return jsonify({
            "answer": "Please login first."
        }), 401

    # ----------------------------
    # API KEY CHECK
    # ----------------------------

    if client is None:

        return jsonify({
            "answer": (
                "⚠️ Gemini API key is missing. "
                "Please check your .env file."
            )
        }), 500

    # ----------------------------
    # GET QUESTION
    # Supports form + JSON
    # ----------------------------

    question = ""

    if request.is_json:

        data = request.get_json(
            silent=True
        ) or {}

        question = (
            data.get("question")
            or data.get("message")
            or ""
        ).strip()

    else:

        question = (
            request.form.get("question")
            or request.form.get("message")
            or ""
        ).strip()

    print("USER QUESTION:", question)

    if not question:

        return jsonify({
            "answer": "Please enter a question."
        }), 400

    # ----------------------------
    # AI REQUEST
    # ----------------------------

    try:

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=question
        )

        answer = response.text

        if not answer:

            answer = (
                "Sorry, I could not generate an answer."
            )

        print("AI ANSWER GENERATED")

    except Exception as e:

        error = str(e)

        print("")
        print("================================")
        print("GEMINI ERROR")
        print(error)
        print("================================")
        print("")

        error_lower = error.lower()

        if "429" in error:

            answer = (
                "⚠️ AI request limit reached. "
                "Please wait a little and try again."
            )

        elif "401" in error or "403" in error:

            answer = (
                "⚠️ Gemini API key is invalid "
                "or not authorized."
            )

        elif "404" in error:

            answer = (
                "⚠️ Gemini model was not found. "
                "Check GEMINI_MODEL in .env."
            )

        elif (
            "connection" in error_lower
            or "network" in error_lower
            or "timeout" in error_lower
            or "11001" in error
        ):

            answer = (
                "⚠️ Internet connection problem. "
                "Please check your internet and try again."
            )

        elif "quota" in error_lower:

            answer = (
                "⚠️ Gemini API quota reached. "
                "Please try again later."
            )

        else:

            answer = (
                "⚠️ AI Error. "
                "Please check the terminal for details."
            )

    # ----------------------------
    # SAVE CHAT HISTORY
    # ----------------------------

    try:

        cursor.execute(
            """
            INSERT INTO chat(
                user_id,
                question,
                answer
            )
            VALUES(?,?,?)
            """,
            (
                session["user_id"],
                question,
                answer
            )
        )

        conn.commit()

    except Exception as e:

        conn.rollback()

        print(
            "CHAT DATABASE ERROR:",
            e
        )

    # ----------------------------
    # SEND ANSWER TO FRONTEND
    # ----------------------------

    return jsonify({
        "answer": answer
    })


# ============================================================
# CHAT HISTORY
# ============================================================

@app.route("/chat_history")
def chat_history():

    if not login_required():

        return redirect("/login")

    try:

        cursor.execute(
            """
            SELECT
                id,
                question,
                answer
            FROM chat
            WHERE user_id=?
            ORDER BY id DESC
            """,
            (
                session["user_id"],
            )
        )

        chats = cursor.fetchall()

    except Exception as e:

        print(
            "CHAT HISTORY ERROR:",
            e
        )

        chats = []

    return render_template(
        "chat_history.html",
        chats=chats
    )


# ============================================================
# DELETE CHAT
# ============================================================

@app.route("/delete_chat/<int:id>")
def delete_chat(id):

    if not login_required():

        return redirect("/login")

    try:

        cursor.execute(
            """
            DELETE FROM chat
            WHERE id=?
            AND user_id=?
            """,
            (
                id,
                session["user_id"]
            )
        )

        conn.commit()

    except Exception as e:

        conn.rollback()

        print(
            "DELETE CHAT ERROR:",
            e
        )

    return redirect(
        "/chat_history"
    )

# ============================================================
# PLANNER
# ============================================================

@app.route("/planner")
def planner():

    if not login_required():
        return redirect("/login")

    try:

        cursor.execute("""
            SELECT id, task, due_date, status
            FROM planner
            WHERE user_id=?
            ORDER BY due_date ASC, id DESC
        """, (session["user_id"],))

        tasks = cursor.fetchall()

    except Exception as e:

        print("PLANNER LOAD ERROR:", e)

        tasks = []

    return render_template(
        "planner.html",
        tasks=tasks
    )


# ============================================================
# ADD STUDY TASK
# ============================================================

@app.route("/add_task", methods=["POST"])
def add_task():

    if not login_required():
        return redirect("/login")

    task = request.form.get("task", "").strip()

    due_date = request.form.get(
        "due_date",
        ""
    ).strip()


    # Check subject/task

    if not task:

        flash(
            "Please enter subject or task.",
            "error"
        )

        return redirect("/planner")


    # Check date

    if not due_date:

        flash(
            "Please select study date.",
            "error"
        )

        return redirect("/planner")


    try:

        cursor.execute("""
            INSERT INTO planner
            (user_id, task, due_date, status)
            VALUES (?, ?, ?, ?)
        """, (
            session["user_id"],
            task,
            due_date,
            "Pending"
        ))

        conn.commit()

        print(
            "TASK SAVED:",
            task,
            due_date
        )

        flash(
            "Study task added successfully!",
            "success"
        )

    except Exception as e:

        conn.rollback()

        print(
            "ADD TASK ERROR:",
            e
        )

        flash(
            "Task could not be added.",
            "error"
        )


    return redirect("/planner")


# ============================================================
# COMPLETE / PENDING TASK
# ============================================================

@app.route("/toggle_task/<int:id>")
def toggle_task(id):

    if not login_required():
        return redirect("/login")


    try:

        # Get current status

        cursor.execute("""
            SELECT status
            FROM planner
            WHERE id=? AND user_id=?
        """, (
            id,
            session["user_id"]
        ))

        task = cursor.fetchone()


        if not task:

            flash(
                "Task not found.",
                "error"
            )

            return redirect("/planner")


        current_status = task[0]


        # Change status

        if current_status == "Pending":

            new_status = "Completed"

        else:

            new_status = "Pending"


        cursor.execute("""
            UPDATE planner
            SET status=?
            WHERE id=? AND user_id=?
        """, (
            new_status,
            id,
            session["user_id"]
        ))


        conn.commit()


        if new_status == "Completed":

            flash(
                "Task marked as Completed! 🎉",
                "success"
            )

        else:

            flash(
                "Task moved back to Pending.",
                "success"
            )


    except Exception as e:

        conn.rollback()

        print(
            "TOGGLE TASK ERROR:",
            e
        )

        flash(
            "Could not update task.",
            "error"
        )


    return redirect("/planner")


# ============================================================
# DELETE TASK
# ============================================================

@app.route("/delete_task/<int:id>")
def delete_task(id):

    if not login_required():
        return redirect("/login")


    try:

        cursor.execute("""
            DELETE FROM planner
            WHERE id=? AND user_id=?
        """, (
            id,
            session["user_id"]
        ))

        conn.commit()


        flash(
            "Study task deleted successfully.",
            "success"
        )


    except Exception as e:

        conn.rollback()

        print(
            "DELETE TASK ERROR:",
            e
        )

        flash(
            "Could not delete task.",
            "error"
        )


    return redirect("/planner")



# ============================================================
# FLASHCARDS
# ============================================================

@app.route("/flashcards")
def flashcards():

    if not login_required():

        return redirect("/login")

    try:

        cursor.execute(
            """
            SELECT
                id,
                question,
                answer
            FROM flashcards
            WHERE user_id=?
            ORDER BY id DESC
            """,
            (
                session["user_id"],
            )
        )

        cards = cursor.fetchall()

    except Exception as e:

        print(
            "FLASHCARD LOAD ERROR:",
            e
        )

        cards = []

    return render_template(
        "flashcards.html",
        cards=cards
    )


# ============================================================
# ADD FLASHCARD
# ============================================================

@app.route("/add_flashcard", methods=["POST"])
def add_flashcard():

    if not login_required():

        return redirect("/login")

    question = request.form.get(
        "question",
        ""
    ).strip()

    answer = request.form.get(
        "answer",
        ""
    ).strip()

    if not question:

        flash(
            "Please enter question.",
            "error"
        )

        return redirect("/flashcards")

    if not answer:

        flash(
            "Please enter answer.",
            "error"
        )

        return redirect("/flashcards")

    try:

        cursor.execute(
            """
            INSERT INTO flashcards(
                user_id,
                question,
                answer
            )
            VALUES(?,?,?)
            """,
            (
                session["user_id"],
                question,
                answer
            )
        )

        conn.commit()

        flash(
            "Flashcard saved successfully!",
            "success"
        )

    except Exception as e:

        conn.rollback()

        print(
            "ADD FLASHCARD ERROR:",
            e
        )

    return redirect(
        "/flashcards"
    )


# ============================================================
# DELETE FLASHCARD
# ============================================================

@app.route("/delete_flashcard/<int:id>")
def delete_flashcard(id):

    if not login_required():

        return redirect("/login")

    try:

        cursor.execute(
            """
            DELETE FROM flashcards
            WHERE id=?
            AND user_id=?
            """,
            (
                id,
                session["user_id"]
            )
        )

        conn.commit()

    except Exception as e:

        conn.rollback()

        print(
            "DELETE FLASHCARD ERROR:",
            e
        )

    return redirect(
        "/flashcards"
    )


# ============================================================
# PROFILE
# ============================================================

@app.route("/profile")
def profile():

    if not login_required():

        return redirect("/login")

    user = None

    try:

        # USER
        cursor.execute(
            """
            SELECT
                fullname,
                email
            FROM users
            WHERE id=?
            """,
            (
                session["user_id"],
            )
        )

        user = cursor.fetchone()

        # NOTES
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM notes
            WHERE user_id=?
            """,
            (
                session["user_id"],
            )
        )

        notes_count = cursor.fetchone()[0]

        # FLASHCARDS
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM flashcards
            WHERE user_id=?
            """,
            (
                session["user_id"],
            )
        )

        flashcards_count = cursor.fetchone()[0]

        # QUIZ
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM quiz
            WHERE user_id=?
            """,
            (
                session["user_id"],
            )
        )

        quiz_count = cursor.fetchone()[0]

        # CHAT
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM chat
            WHERE user_id=?
            """,
            (
                session["user_id"],
            )
        )

        chats_count = cursor.fetchone()[0]

        # PLANNER
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM planner
            WHERE user_id=?
            """,
            (
                session["user_id"],
            )
        )

        tasks_count = cursor.fetchone()[0]

    except Exception as e:

        print(
            "PROFILE ERROR:",
            e
        )

        notes_count = 0
        flashcards_count = 0
        quiz_count = 0
        chats_count = 0
        tasks_count = 0

    return render_template(
        "profile.html",
        user=user,
        notes=notes_count,
        flashcards=flashcards_count,
        quiz=quiz_count,
        chats=chats_count,
        tasks=tasks_count
    )


# ============================================================
# TEST AI ROUTE
# ============================================================

@app.route("/test_ai")
def test_ai():

    if client is None:

        return jsonify({
            "status": "ERROR",
            "message": "Gemini API key missing"
        })

    try:

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents="Reply only: AI is working!"
        )

        return jsonify({
            "status": "SUCCESS",
            "model": GEMINI_MODEL,
            "answer": response.text
        })

    except Exception as e:

        return jsonify({
            "status": "ERROR",
            "message": str(e)
        }), 500


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":

    print("")
    print("========================================")
    print("     AI STUDY ASSISTANT STARTED")
    print("========================================")
    print("URL: http://127.0.0.1:5000")
    print("AI Model:", GEMINI_MODEL)
    print("========================================")
    print("")

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )