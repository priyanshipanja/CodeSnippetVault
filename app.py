from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = "code-snippet-vault-secret-key"

DATABASE = "snippet_vault.db"


# ---------------- DATABASE ----------------

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS snippets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            language TEXT NOT NULL,
            tags TEXT,
            description TEXT,
            code TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()

# ---------------- LOGIN ----------------

@app.route("/")
def home():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():

    message = ""

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(user["password"], password):

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            return redirect(url_for("dashboard"))

        else:
            message = "Invalid email or password."

    return render_template("login.html", message=message)


# ---------------- REGISTER ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    message = ""

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if not name or not email or not password:

            message = "Please fill in all required fields."

        elif password != confirm_password:

            message = "Passwords do not match."

        else:

            conn = get_db()

            existing_user = conn.execute(
                "SELECT * FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing_user:

                message = "An account with this email already exists."

            else:

                hashed_password = generate_password_hash(password)

                conn.execute(
                    """
                    INSERT INTO users (name, email, password)
                    VALUES (?, ?, ?)
                    """,
                    (name, email, hashed_password)
                )

                conn.commit()
                conn.close()

                return redirect(url_for("login"))

            conn.close()

    return render_template("register.html", message=message)

@app.route("/dashboard")
def dashboard():

    # =========================================
    # CHECK LOGIN
    # =========================================

    if "user_id" not in session:
        return redirect(url_for("login"))


    # =========================================
    # DATABASE CONNECTION
    # =========================================

    conn = get_db()

    user_id = session["user_id"]


    # =========================================
    # TOTAL SNIPPETS
    # =========================================

    total_snippets = conn.execute(
        """
        SELECT COUNT(*)
        FROM snippets
        WHERE user_id = ?
        """,
        (user_id,)
    ).fetchone()[0]


    # =========================================
    # TOTAL DIFFERENT LANGUAGES
    # =========================================

    total_languages = conn.execute(
        """
        SELECT COUNT(DISTINCT language)
        FROM snippets
        WHERE user_id = ?
        """,
        (user_id,)
    ).fetchone()[0]


    # =========================================
    # LANGUAGE COUNTS
    # =========================================

    language_rows = conn.execute(
        """
        SELECT language, COUNT(*) AS count
        FROM snippets
        WHERE user_id = ?
        GROUP BY language
        """,
        (user_id,)
    ).fetchall()


    language_counts = {}

    for row in language_rows:

        language_counts[row["language"]] = row["count"]


    # =========================================
    # POPULAR LANGUAGES
    # =========================================

    popular_languages = [

        {
            "name": "Python",
            "count": language_counts.get("Python", 0)
        },

        {
            "name": "JavaScript",
            "count": language_counts.get("JavaScript", 0)
        },

        {
            "name": "Java",
            "count": language_counts.get("Java", 0)
        },

        {
            "name": "C++",
            "count": language_counts.get("C++", 0)
        },

        {
            "name": "SQL",
            "count": language_counts.get("SQL", 0)
        }

    ]


    # =========================================
    # TOTAL UNIQUE TAGS
    # =========================================

    rows = conn.execute(
        """
        SELECT tags
        FROM snippets
        WHERE user_id = ?
        """,
        (user_id,)
    ).fetchall()


    unique_tags = set()


    for row in rows:

        if row["tags"]:

            tags = row["tags"].split(",")


            for tag in tags:

                tag = tag.strip().lower()


                if tag:

                    unique_tags.add(tag)


    total_tags = len(unique_tags)


    # =========================================
    # RECENT SNIPPETS
    # =========================================

    recent_snippets = conn.execute(
        """
        SELECT *
        FROM snippets
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT 5
        """,
        (user_id,)
    ).fetchall()


    # =========================================
    # CLOSE DATABASE
    # =========================================

    conn.close()


    # =========================================
    # SEND DATA TO DASHBOARD
    # =========================================

    return render_template(
        "index.html",

        user_name=session["user_name"],

        total_snippets=total_snippets,

        total_languages=total_languages,

        total_tags=total_tags,

        recent_snippets=recent_snippets,

        popular_languages=popular_languages
    )
# ---------------- EDIT SNIPPET ----------------
@app.route("/snippet/<int:snippet_id>")
def view_snippet(snippet_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()

    snippet = conn.execute(
        """
        SELECT *
        FROM snippets
        WHERE id = ? AND user_id = ?
        """,
        (snippet_id, session["user_id"])
    ).fetchone()

    conn.close()

    if snippet is None:
        return redirect(url_for("all_snippets"))

    return render_template(
        "view_snippet.html",
        snippet=snippet,
        user_name=session["user_name"]
    )
@app.route("/snippet/<int:snippet_id>/edit", methods=["GET", "POST"])
def edit_snippet(snippet_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()

    snippet = conn.execute(
        """
        SELECT *
        FROM snippets
        WHERE id = ? AND user_id = ?
        """,
        (snippet_id, session["user_id"])
    ).fetchone()

    if snippet is None:
        conn.close()
        return redirect(url_for("all_snippets"))

    message = ""

    if request.method == "POST":

        title = request.form["title"].strip()
        language = request.form["language"].strip()
        tags = request.form["tags"].strip()
        description = request.form["description"].strip()
        code = request.form["code"].strip()

        if not title or not language or not code:

            message = "Title, programming language, and source code are required."

        else:

            conn.execute(
                """
                UPDATE snippets
                SET title = ?,
                    language = ?,
                    tags = ?,
                    description = ?,
                    code = ?
                WHERE id = ? AND user_id = ?
                """,
                (
                    title,
                    language,
                    tags,
                    description,
                    code,
                    snippet_id,
                    session["user_id"]
                )
            )

            conn.commit()
            conn.close()

            return redirect(
                url_for(
                    "view_snippet",
                    snippet_id=snippet_id
                )
            )

    conn.close()

    return render_template(
        "edit_snippet.html",
        snippet=snippet,
        message=message,
        user_name=session["user_name"]
    )
# ---------------- DELETE SNIPPET ----------------

@app.route("/snippet/<int:snippet_id>/delete", methods=["POST"])
def delete_snippet(snippet_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()

    snippet = conn.execute(
        """
        SELECT *
        FROM snippets
        WHERE id = ? AND user_id = ?
        """,
        (snippet_id, session["user_id"])
    ).fetchone()

    if snippet is None:
        conn.close()
        return redirect(url_for("all_snippets"))

    conn.execute(
        """
        DELETE FROM snippets
        WHERE id = ? AND user_id = ?
        """,
        (snippet_id, session["user_id"])
    )

    conn.commit()
    conn.close()

    return redirect(url_for("all_snippets"))
# ---------------- SEARCH SNIPPETS ----------------

@app.route("/search")
def search_snippets():

    if "user_id" not in session:
        return redirect(url_for("login"))

    query = request.args.get("q", "").strip()

    conn = get_db()

    if query:

        search_term = f"%{query}%"

        snippets = conn.execute(
            """
            SELECT *
            FROM snippets
            WHERE user_id = ?
            AND (
                title LIKE ?
                OR language LIKE ?
                OR tags LIKE ?
                OR description LIKE ?
                OR code LIKE ?
            )
            ORDER BY created_at DESC
            """,
            (
                session["user_id"],
                search_term,
                search_term,
                search_term,
                search_term,
                search_term
            )
        ).fetchall()

    else:

        snippets = []

    conn.close()

    return render_template(
        "search.html",
        snippets=snippets,
        query=query,
        user_name=session["user_name"]
    )
# ---------------- LANGUAGES ----------------

@app.route("/languages")
def languages():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()

    languages = conn.execute(
        """
        SELECT language, COUNT(*) AS snippet_count
        FROM snippets
        WHERE user_id = ?
        GROUP BY language
        ORDER BY language ASC
        """,
        (session["user_id"],)
    ).fetchall()

    conn.close()

    return render_template(
        "languages.html",
        languages=languages,
        user_name=session["user_name"]
    )
# ---------------- TAGS ----------------

@app.route("/tags")
def tags():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()

    rows = conn.execute(
        """
        SELECT tags
        FROM snippets
        WHERE user_id = ?
        """,
        (session["user_id"],)
    ).fetchall()

    conn.close()

    tag_counts = {}

    for row in rows:

        if row["tags"]:

            snippet_tags = row["tags"].split(",")

            for tag in snippet_tags:

                tag = tag.strip()

                if tag:

                    tag_key = tag.lower()

                    if tag_key in tag_counts:
                        tag_counts[tag_key]["count"] += 1
                    else:
                        tag_counts[tag_key] = {
                            "name": tag,
                            "count": 1
                        }

    tags_list = sorted(
        tag_counts.values(),
        key=lambda item: item["name"].lower()
    )

    return render_template(
        "tags.html",
        tags=tags_list,
        user_name=session["user_name"]
    )
# ---------------- ALL SNIPPETS ----------------

@app.route("/snippets")
def all_snippets():

    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()

    snippets = conn.execute(
        """
        SELECT *
        FROM snippets
        WHERE user_id = ?
        ORDER BY created_at DESC
        """,
        (session["user_id"],)
    ).fetchall()

    conn.close()

    return render_template(
        "all_snippets.html",
        snippets=snippets,
        user_name=session["user_name"]
    )
# ---------------- ADD SNIPPET ----------------

@app.route("/add-snippet", methods=["GET", "POST"])
def add_snippet():

    if "user_id" not in session:
        return redirect(url_for("login"))

    message = ""

    if request.method == "POST":

        title = request.form["title"].strip()
        language = request.form["language"].strip()
        tags = request.form["tags"].strip()
        description = request.form["description"].strip()
        code = request.form["code"].strip()

        if not title or not language or not code:

            message = "Title, programming language, and source code are required."

        else:

            conn = get_db()

            conn.execute(
                """
                INSERT INTO snippets
                (user_id, title, language, tags, description, code)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    session["user_id"],
                    title,
                    language,
                    tags,
                    description,
                    code
                )
            )

            conn.commit()
            conn.close()

            return redirect(url_for("dashboard"))

    return render_template(
    "add_snippet.html",
    message=message,
    user_name=session["user_name"]
)


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# ---------------- START APPLICATION ----------------
@app.route("/settings")
def settings():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "settings.html",
        user_name=session["user_name"]
    )
create_tables()

if __name__ == "__main__":
    app.run(debug=True)