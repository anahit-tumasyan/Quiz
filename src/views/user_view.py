import tkinter as tk
from tkinter import ttk
from typing import List, Dict


class UserView:
    def __init__(self, root: tk.Tk, on_start_quiz, on_next_submit, on_logout):
        self.frame = ttk.Frame(root, padding=20)
        self.on_start_quiz = on_start_quiz
        self.on_next_submit = on_next_submit
        self.on_logout = on_logout

        self.current_button_mode = "next"
        self._build()

    def _build(self):
        ttk.Label(self.frame, text="Take Quiz", font=("Arial", 14, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 10)
        )
        ttk.Label(self.frame, text="Choose quiz", font=("Arial", 13)).grid(row=1, column=0, sticky="w")
        self.quiz_choice_var = tk.StringVar()
        self.quiz_choice = ttk.Combobox(
            self.frame, textvariable=self.quiz_choice_var, state="readonly", width=45, font=("Arial", 13)
        )
        self.quiz_choice.grid(row=1, column=1, pady=5, sticky="w")
        ttk.Button(self.frame, text="Start", command=self.on_start_quiz, style="TButton").grid(
            row=1, column=2, padx=5
        )

        ttk.Separator(self.frame, orient="horizontal").grid(
            row=2, column=0, columnspan=3, sticky="ew", pady=10
        )

        self.question_label = ttk.Label(self.frame, text="", wraplength=520, font=("Arial", 13))
        self.question_label.grid(row=3, column=0, columnspan=3, sticky="w")
        self.answer_var = tk.IntVar(value=-1)
        self.option_buttons = []
        for i in range(4):
            rb = ttk.Radiobutton(
                self.frame,
                text="",
                variable=self.answer_var,
                value=i,
                style="TRadiobutton"
            )
            rb.grid(row=4 + i, column=0, columnspan=3, sticky="w", pady=2)
            self.option_buttons.append(rb)

        self.nav_button = ttk.Button(self.frame, text="Next", command=self.on_next_submit, style="TButton")
        self.nav_button.grid(row=8, column=2, sticky="e", pady=10)

        ttk.Button(
            self.frame, text="Log out", command=self.on_logout, style="TButton"
        ).grid(row=9, column=2, sticky="e", pady=5)

        ttk.Separator(self.frame, orient="horizontal").grid(
            row=10, column=0, columnspan=3, sticky="ew", pady=10
        )
        ttk.Label(self.frame, text="Your previous scores", font=("Arial", 14, "bold")).grid(
            row=11, column=0, columnspan=3, sticky="w"
        )
        cols = ("quiz", "score", "date")
        self.history = ttk.Treeview(self.frame, columns=cols, show="headings", height=6)
        self.history.heading("quiz", text="Quiz")
        self.history.heading("score", text="Score %")
        self.history.heading("date", text="Date")
        self.history.column("quiz", width=280)
        self.history.column("score", width=80, anchor="center")
        self.history.column("date", width=160)
        self.history.grid(row=12, column=0, columnspan=3, sticky="nsew", pady=5)
        scrollbar = ttk.Scrollbar(self.frame, orient="vertical", command=self.history.yview)
        scrollbar.grid(row=12, column=3, sticky="ns")
        self.history.configure(yscrollcommand=scrollbar.set)

    # Helpers for app
    def set_quiz_choices(self, quizzes: List[Dict]):
        values = [f"{row['quiz_id']}: {row['title']}" for row in quizzes]
        self.quiz_choice["values"] = values
        if values:
            self.quiz_choice.current(0)
        else:
            self.quiz_choice.set("")

    def selected_quiz_id(self) -> int | None:
        choice = self.quiz_choice_var.get()
        if not choice:
            return None
        return int(choice.split(":")[0])

    def show_question(self, idx: int, total: int, question: Dict):
        self.question_label.config(
            text=f"Question {idx + 1}/{total}: {question['text']}"
        )
        options = question["options"]
        for i, rb in enumerate(self.option_buttons):
            if i < len(options):
                label = options[i].get("text", options[i].get("option_text", ""))
                rb.config(text=label)
                rb.state(["!disabled"])
            else:
                rb.config(text="")
                rb.state(["disabled"])

    def set_nav_mode(self, mode: str):
        # mode: "next" or "submit"
        self.current_button_mode = mode
        self.nav_button.config(text="Submit" if mode == "submit" else "Next")

    def set_selected_answer(self, idx: int):
        self.answer_var.set(idx)

    def get_selected_answer(self) -> int:
        return self.answer_var.get()

    def reset_question_area(self):
        self.question_label.config(text="")
        for rb in self.option_buttons:
            rb.config(text="")
        self.set_nav_mode("next")
        self.answer_var.set(-1)

    def set_history(self, attempts: List[Dict]):
        for row in self.history.get_children():
            self.history.delete(row)
        for att in attempts:
            self.history.insert(
                "",
                "end",
                values=(
                    att.get("quiz_title", ""),
                    att.get("score", ""),
                    att.get("started_at", ""),
                ),
            )

