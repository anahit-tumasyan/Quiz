from typing import List, Dict, Optional, Tuple

from db import get_conn


def get_user(username: str) -> Optional[Dict]:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT user_id, username, role FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    return dict(row) if row else None


def create_user(username: str, role: str) -> Dict:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO users (username, role) VALUES (?, ?)", (username, role)
        )
    return {"user_id": cur.lastrowid, "username": username, "role": role}


def list_quizzes() -> List[Dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT quiz_id, title, description FROM quizzes ORDER BY created_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def create_quiz(title: str, description: str, created_by: int) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO quizzes (title, description, created_by) VALUES (?, ?, ?)",
            (title, description, created_by),
        )
    return cur.lastrowid


def add_question_with_options(
    quiz_id: int, text: str, options: List[str], correct_index: int
) -> int:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO questions (quiz_id, text) VALUES (?, ?)", (quiz_id, text)
        )
        question_id = cur.lastrowid
        for idx, opt_text in enumerate(options):
            conn.execute(
                "INSERT INTO options (question_id, option_text, is_correct) VALUES (?, ?, ?)",
                (question_id, opt_text, 1 if idx == correct_index else 0),
            )
    return question_id


def get_quiz_questions_with_options(quiz_id: int) -> List[Dict]:
    with get_conn() as conn:
        questions = conn.execute(
            "SELECT question_id, text FROM questions WHERE quiz_id = ? ORDER BY question_id",
            (quiz_id,),
        ).fetchall()
        qids = [q["question_id"] for q in questions]
        if not qids:
            return []
        placeholders = ",".join("?" for _ in qids)
        options = conn.execute(
            f"""
            SELECT option_id, question_id, option_text, is_correct
            FROM options
            WHERE question_id IN ({placeholders})
            ORDER BY option_id
            """,
            qids,
        ).fetchall()

    opts_by_q: Dict[int, List[Dict]] = {}
    for opt in options:
        opts_by_q.setdefault(opt["question_id"], []).append(
            {
                "option_id": opt["option_id"],
                "text": opt["option_text"],
                "is_correct": opt["is_correct"],
            }
        )

    return [
        {
            "question_id": q["question_id"],
            "text": q["text"],
            "options": opts_by_q.get(q["question_id"], []),
        }
        for q in questions
    ]


def record_attempt(quiz_id: int, user_id: int, answers: List[Tuple[int, int]]) -> float:
    if not answers:
        return 0.0

    with get_conn() as conn:
        correct = 0
        total = len(answers)
        for question_id, option_id in answers:
            row = conn.execute(
                "SELECT is_correct FROM options WHERE option_id = ? AND question_id = ?",
                (option_id, question_id),
            ).fetchone()
            if row and row["is_correct"] == 1:
                correct += 1

        score_pct = round((correct / total) * 100, 2)
        cur = conn.execute(
            "INSERT INTO quiz_attempts (quiz_id, user_id, score) VALUES (?, ?, ?)",
            (quiz_id, user_id, score_pct),
        )
        attempt_id = cur.lastrowid
        for question_id, option_id in answers:
            conn.execute(
                """
                INSERT INTO attempt_answers (attempt_id, question_id, selected_option_id)
                VALUES (?, ?, ?)
                """,
                (attempt_id, question_id, option_id),
            )
    return score_pct


def get_attempts_for_user(user_id: int, limit: int = 30) -> List[Dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT qa.attempt_id, qa.score, qa.started_at, q.title AS quiz_title
            FROM quiz_attempts qa
            JOIN quizzes q ON q.quiz_id = qa.quiz_id
            WHERE qa.user_id = ?
            ORDER BY qa.started_at DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()
    return [dict(r) for r in rows]


def seed_sample_quiz():
    """Seed one sample quiz if none exist."""
    with get_conn() as conn:
        has_quiz = conn.execute("SELECT 1 FROM quizzes LIMIT 1").fetchone()
        if has_quiz:
            return

        admin = conn.execute(
            "SELECT user_id FROM users WHERE username = 'admin' LIMIT 1"
        ).fetchone()
        if not admin:
            cur_admin = conn.execute(
                "INSERT INTO users (username, role) VALUES ('admin', 'admin')"
            )
            admin_id = cur_admin.lastrowid
        else:
            admin_id = admin["user_id"]

        cur_quiz = conn.execute(
            "INSERT INTO quizzes (title, description, created_by) VALUES (?, ?, ?)",
            (
                "Sample: Math, Python, SQL",
                "Try this to see how quizzes look.",
                admin_id,
            ),
        )
        quiz_id = cur_quiz.lastrowid

        sample_questions = [
            ("What is 7 * 8?", ["54", "56", "58", "60"], 1),
            ("In Python, what does len([]) return?", ["0", "1", "None", "Error"], 0),
            ("SQL: Which clause filters rows before grouping?", ["WHERE", "HAVING", "GROUP BY", "ORDER BY"], 0),
            ("Which Python keyword defines a function?", ["func", "define", "def", "lambda"], 2),
            ("SQL: What does SELECT COUNT(*) return?", ["Number of columns", "Number of rows", "Sum of numeric fields", "Distinct rows only"], 1),
        ]

        for text, options, correct_idx in sample_questions:
            cur_q = conn.execute(
                "INSERT INTO questions (quiz_id, text) VALUES (?, ?)", (quiz_id, text)
            )
            qid = cur_q.lastrowid
            for idx, opt_text in enumerate(options):
                conn.execute(
                    "INSERT INTO options (question_id, option_text, is_correct) VALUES (?, ?, ?)",
                    (qid, opt_text, 1 if idx == correct_idx else 0),
                )

