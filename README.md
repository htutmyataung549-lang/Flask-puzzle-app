# Classic Puzzle Hub (Flask)

A simple, classic puzzle-solving web application built with **Python** and **Flask**, featuring player name entry via session, difficulty filtering, pagination, score tracking, answer verification, and custom 404 handling.

## Features

- **Player Name Gate (`/login` & `/logout`):** Prompts players to enter their name before accessing the home page and puzzle routes (`@app.before_request`).
- **Home Dashboard (`/`):** Displays player greeting, topic info, current score, solved puzzle count (`solved / total`), quick navigation to puzzles, **Reset Score**, and **Change Name**.
- **Puzzle List (`/puzzles`):**
  - Filter puzzles by difficulty: `All`, `Easy`, `Medium`, `Hard`.
  - Pagination (`5` puzzles per page) preserving the selected difficulty filter.
  - Reset score directly from the list view.
- **Solve Puzzle (`/puzzle/<int:puzzle_id>`):**
  - Case-insensitive answer checking with trimmed input.
  - Tracks `score` and `solved_ids` in the Flask `session` so the same puzzle cannot award points twice in a session.
  - Displays feedback, reveals the answer (`show_answer`), and provides `Next Puzzle` navigation within the selected difficulty list.
- **404 Error Page (`templates/404.html`):** Renders a styled 404 page when a non-existent puzzle ID is requested.
- **Template Inheritance (`templates/base.html`):** Shared HTML structure and external stylesheet (`static/style.css`) across pages.

## Project Structure

```text
flask-puzzle-app/
├── app.py
├── puzzles_data.py
├── README.md
├── static/
│   └── style.css
└── templates/
    ├── 404.html
    ├── base.html
    ├── index.html
    ├── login.html
    ├── puzzles.html
    └── solve.html