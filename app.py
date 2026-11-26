import math

from flask import Flask, redirect, render_template, request, session, url_for

from puzzles_data import puzzles

app = Flask(__name__)
app.secret_key = "dev-puzzle-secret-key"

VALID_DIFFICULTIES = ["All", "Easy", "Medium", "Hard"]


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        name = request.form.get("player_name", "").strip()
        if name:
            session["player_name"] = name
            session.modified = True
            return redirect(url_for("home"))
        error = "Please enter your name."

    return render_template(
        "login.html",
        page_title="Login",
        error=error,
    )


@app.before_request
def require_player_name():
    allowed_endpoints = ("login", "static")
    if request.endpoint in allowed_endpoints or request.endpoint is None:
        return None

    if not session.get("player_name"):
        return redirect(url_for("login"))


@app.route("/logout", methods=["POST"])
def logout():
    session.pop("player_name", None)
    return redirect(url_for("login"))


@app.route("/")
def home():
    player_name = session.get("player_name")
    if not player_name:
        return redirect(url_for("login"))

    score = session.get("score", 0)
    solved_ids = session.get("solved_ids", [])

    return render_template(
        "index.html",
        page_title="Classic Puzzle Hub",
        heading="Puzzle Challenge",
        player_name=player_name,
        topic="Riddles & Logic Puzzles",
        score=score,
        solved_count=len(solved_ids),
        total_puzzles=len(puzzles),
    )


def get_filtered_puzzles(difficulty: str):
    if difficulty in ("Easy", "Medium", "Hard"):
        return [p for p in puzzles if p["difficulty"].lower() == difficulty.lower()]
    return puzzles


@app.route("/reset-score", methods=["POST"])
def reset_score():
    session["score"] = 0
    session["solved_ids"] = []
    session.modified = True

    next_page = request.form.get("next_page", "home")
    if next_page == "puzzles":
        difficulty = request.form.get("difficulty", "All")
        return redirect(url_for("puzzle_list", difficulty=difficulty))

    return redirect(url_for("home"))


@app.route("/puzzles")
def puzzle_list():
    selected_difficulty = request.args.get("difficulty", "All")
    if selected_difficulty not in VALID_DIFFICULTIES:
        selected_difficulty = "All"

    filtered = get_filtered_puzzles(selected_difficulty)

    per_page = 5
    total_items = len(filtered)
    total_pages = math.ceil(total_items / per_page) if total_items > 0 else 1

    page = request.args.get("page", 1, type=int)
    if page < 1:
        page = 1
    elif page > total_pages:
        page = total_pages

    start = (page - 1) * per_page
    end = start + per_page
    paginated_puzzles = filtered[start:end]

    return render_template(
        "puzzles.html",
        page_title="Puzzle List",
        puzzles=paginated_puzzles,
        page=page,
        total_pages=total_pages,
        selected_difficulty=selected_difficulty,
        difficulties=VALID_DIFFICULTIES,
        score=session.get("score", 0),
    )


@app.route("/puzzle/<int:puzzle_id>", methods=["GET", "POST"])
def solve_puzzle(puzzle_id):
    selected_difficulty = request.args.get("difficulty", "All")
    if selected_difficulty not in VALID_DIFFICULTIES:
        selected_difficulty = "All"

    puzzle_index = next(
        (i for i, p in enumerate(puzzles) if p["id"] == puzzle_id),
        None,
    )
    if puzzle_index is None:
        return render_template("404.html", requested_id=puzzle_id), 404

    puzzle = puzzles[puzzle_index]

    # ရွေးထားတဲ့ difficulty အလိုက် next puzzle ကို ရှာခြင်း
    category_list = get_filtered_puzzles(selected_difficulty)
    cat_index = next(
        (i for i, p in enumerate(category_list) if p["id"] == puzzle_id),
        None,
    )
    next_puzzle_id = (
        category_list[cat_index + 1]["id"]
        if cat_index is not None and cat_index + 1 < len(category_list)
        else None
    )

    feedback = None
    is_correct = None
    submitted_answer = ""
    show_answer = False

    session.setdefault("score", 0)
    session.setdefault("solved_ids", [])

    if request.method == "POST":
        submitted_answer = request.form.get("answer", "").strip()
        show_answer = True

        if submitted_answer.lower() == puzzle["answer"].lower():
            is_correct = True
            if puzzle["id"] not in session["solved_ids"]:
                session["score"] += 1
                session["solved_ids"].append(puzzle["id"])
                session.modified = True
                feedback = "Correct! (+1 point)"
            else:
                feedback = "Correct! (Already scored)"
        else:
            is_correct = False
            feedback = "Wrong! Here is the answer:"

    return render_template(
        "solve.html",
        page_title=puzzle["title"],
        puzzle=puzzle,
        next_puzzle_id=next_puzzle_id,
        selected_difficulty=selected_difficulty,
        feedback=feedback,
        is_correct=is_correct,
        submitted_answer=submitted_answer,
        show_answer=show_answer,
        score=session.get("score", 0),
    )


if __name__ == "__main__":
    app.run(debug=True)
