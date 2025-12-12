import tkinter as tk
from tkinter import ttk
from typing import List, Dict, Tuple


class AdminView:
    def __init__(self, root: tk.Tk, on_refresh, on_create_quiz, on_add_question, on_logout):
        self.frame = ttk.Frame(root, padding=20)
        self.on_refresh = on_refresh
        self.on_create_quiz = on_create_quiz
        self.on_add_question = on_add_question
        self.on_logout = on_logout

        self._build()

    def _build(self):
        # Configure grid columns for proper sizing
        self.frame.columnconfigure(0, weight=0, minsize=200)
        self.frame.columnconfigure(1, weight=1, minsize=300)
        self.frame.columnconfigure(2, weight=0, minsize=120)
        self.frame.columnconfigure(3, weight=1, minsize=250)
        
        # Configure rows to allow proper spacing
        for i in range(17):
            self.frame.rowconfigure(i, weight=0)
        
        # Title
        ttk.Label(self.frame, text="Admin: Manage Quizzes", font=("Arial", 14, "bold")).grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 15)
        )

        # Left section: Quiz list
        ttk.Label(self.frame, text="Existing quizzes", font=("Arial", 13)).grid(
            row=1, column=0, sticky="w", pady=(0, 5)
        )
        ttk.Button(self.frame, text="Refresh", command=self.on_refresh).grid(
            row=1, column=0, sticky="e", pady=(0, 5)
        )
        self.quiz_listbox = tk.Listbox(self.frame, height=8, width=35, font=("Arial", 13))
        self.quiz_listbox.grid(row=2, column=0, rowspan=6, sticky="nsew", pady=(0, 10))

        # Right section: Create quiz
        ttk.Label(self.frame, text="Create new quiz", font=("Arial", 13, "bold")).grid(
            row=1, column=2, columnspan=2, sticky="w", pady=(0, 5)
        )
        ttk.Label(self.frame, text="Title:", font=("Arial", 13)).grid(
            row=2, column=2, sticky="w", padx=(10, 5), pady=5
        )
        self.quiz_title_var = tk.StringVar()
        ttk.Entry(self.frame, textvariable=self.quiz_title_var, width=35, font=("Arial", 13)).grid(
            row=2, column=3, sticky="ew", padx=5, pady=5
        )
        ttk.Label(self.frame, text="Description:", font=("Arial", 13)).grid(
            row=3, column=2, sticky="w", padx=(10, 5), pady=5
        )
        self.quiz_desc_var = tk.StringVar()
        ttk.Entry(self.frame, textvariable=self.quiz_desc_var, width=35, font=("Arial", 13)).grid(
            row=3, column=3, sticky="ew", padx=5, pady=5
        )
        ttk.Button(self.frame, text="Create quiz", command=self.on_create_quiz, style="TButton").grid(
            row=4, column=2, columnspan=2, sticky="e", padx=10, pady=10
        )

        # Add question section
        ttk.Separator(self.frame, orient="horizontal").grid(
            row=8, column=0, columnspan=4, sticky="ew", pady=15
        )
        ttk.Label(self.frame, text="Add question to selected quiz", font=("Arial", 13, "bold")).grid(
            row=9, column=0, columnspan=4, sticky="w", pady=(0, 10)
        )
        ttk.Label(self.frame, text="Question text:", font=("Arial", 13)).grid(
            row=10, column=0, sticky="w", padx=5, pady=5
        )
        self.question_text_var = tk.StringVar()
        ttk.Entry(self.frame, textvariable=self.question_text_var, width=50, font=("Arial", 13)).grid(
            row=10, column=1, columnspan=3, sticky="ew", padx=5, pady=5
        )

        self.option_vars = [tk.StringVar() for _ in range(4)]
        self.correct_var = tk.IntVar(value=0)
        for idx in range(4):
            ttk.Label(self.frame, text=f"Option {idx+1}:", font=("Arial", 13)).grid(
                row=11 + idx, column=0, sticky="w", padx=5, pady=5
            )
            ttk.Entry(
                self.frame, textvariable=self.option_vars[idx], width=40, font=("Arial", 13)
            ).grid(row=11 + idx, column=1, columnspan=2, sticky="ew", padx=5, pady=5)
            ttk.Radiobutton(
                self.frame,
                text="Correct",
                variable=self.correct_var,
                value=idx,
                style="TRadiobutton"
            ).grid(row=11 + idx, column=3, sticky="w", padx=5, pady=5)

        ttk.Button(self.frame, text="Add question", command=self.on_add_question).grid(
            row=15, column=2, columnspan=2, sticky="e", padx=10, pady=15
        )

        ttk.Button(
            self.frame,
            text="Log out",
            command=self.on_logout,
        ).grid(row=16, column=2, columnspan=2, sticky="e", padx=10, pady=5)

    # Helpers for app
    def set_quizzes(self, quizzes: List[Dict]):
        self.quiz_listbox.delete(0, tk.END)
        for row in quizzes:
            self.quiz_listbox.insert(tk.END, f"{row['quiz_id']}: {row['title']}")

    def selected_quiz_id(self) -> int | None:
        selection = self.quiz_listbox.curselection()
        if not selection:
            return None
        value = self.quiz_listbox.get(selection[0])
        return int(value.split(":")[0])

    def quiz_form_data(self) -> Tuple[str, str]:
        return self.quiz_title_var.get().strip(), self.quiz_desc_var.get().strip()

    def clear_quiz_form(self):
        self.quiz_title_var.set("")
        self.quiz_desc_var.set("")

    def question_form_data(self) -> Tuple[str, list[str], int]:
        text = self.question_text_var.get().strip()
        options = [v.get().strip() for v in self.option_vars]
        correct_index = self.correct_var.get()
        return text, options, correct_index

    def clear_question_form(self):
        self.question_text_var.set("")
        for var in self.option_vars:
            var.set("")
        self.correct_var.set(0)

