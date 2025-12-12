import tkinter as tk
from tkinter import messagebox, ttk

from db import init_db, ensure_default_admin
import services as svc
from views.admin_view import AdminView
from views.user_view import UserView


class QuizApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Quiz Builder")
        self.user = None

        self.login_frame = ttk.Frame(root, padding=30)
        self.admin_view = AdminView(
            root,
            on_refresh=self.refresh_quiz_list,
            on_create_quiz=self.create_quiz,
            on_add_question=self.add_question,
            on_logout=lambda: self.show_frame(self.login_frame),
        )
        self.user_view = UserView(
            root,
            on_start_quiz=self.start_quiz,
            on_next_submit=self.next_or_submit,
            on_logout=lambda: self.show_frame(self.login_frame),
        )

        self.current_quiz = None
        self.questions = []
        self.current_index = 0
        self.selections = []

        self._build_login()
        self.show_frame(self.login_frame)

    def show_frame(self, frame):
        for f in (self.login_frame, self.admin_view.frame, self.user_view.frame):
            f.pack_forget()
        frame.pack(fill="both", expand=True)
        
        if frame == self.login_frame:
            self._resize_window(450, 350, 400, 300) 
        elif frame == self.admin_view.frame:
            self._resize_window(1000, 670, 1200, 600) 
        else:
            self._resize_window(700, 550, 800, 450)  
    
    def _resize_window(self, width, height, min_width, min_height):
        """Resize and center the window"""
        self.root.minsize(min_width, min_height)
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        center_x = int(screen_width / 2 - width / 2)
        center_y = int(screen_height / 2 - height / 2)
        self.root.geometry(f"{width}x{height}+{center_x}+{center_y}")

    def _build_login(self):
        self.login_frame.columnconfigure(0, weight=1)
        self.login_frame.columnconfigure(1, weight=0)
        self.login_frame.columnconfigure(2, weight=1)
        
        ttk.Label(self.login_frame, text="Username:").grid(row=0, column=1, sticky="w", pady=10)
        
        self.username_var = tk.StringVar()
        username_entry = ttk.Entry(self.login_frame, textvariable=self.username_var, width=30)
        username_entry.grid(row=1, column=1, pady=5, padx=10, sticky="ew")

        role_label = ttk.Label(self.login_frame, text="Role:")
        role_label.grid(row=2, column=1, sticky="w", pady=10)
        
        role_frame = ttk.Frame(self.login_frame)
        role_frame.grid(row=3, column=1, pady=5, sticky="w")
        
        self.role_var = tk.StringVar(value="user")
        ttk.Radiobutton(
            role_frame, text="User", variable=self.role_var, value="user"
        ).pack(side="left", padx=5)
        ttk.Radiobutton(
            role_frame, text="Admin", variable=self.role_var, value="admin"
        ).pack(side="left", padx=5)

        login_button = ttk.Button(self.login_frame, text="Login", command=self.handle_login)
        login_button.grid(row=4, column=1, pady=20, sticky="ew")

    def handle_login(self):
        username = self.username_var.get().strip()
        role = self.role_var.get()
        if not username:
            messagebox.showwarning("Missing", "Enter a username")
            return

        existing = svc.get_user(username)
        if existing:
            if existing["role"] != role:
                messagebox.showinfo(
                    "Role updated",
                    f"Username '{username}' already exists with role '{existing['role']}'. "
                    f"Logging in with the saved role."
                )
            self.user = existing
        else:
            self.user = svc.create_user(username, role)

        if self.user["role"] == "admin":
            self.refresh_quiz_list()
            self.show_frame(self.admin_view.frame)
        else:
            self.load_quiz_choices()
            self.refresh_history()
            self.show_frame(self.user_view.frame)

    def refresh_quiz_list(self):
        self.admin_view.set_quizzes(svc.list_quizzes())

    def _selected_quiz_id(self):
        return self.admin_view.selected_quiz_id()

    def create_quiz(self):
        title, desc = self.admin_view.quiz_form_data()
        if not title:
            messagebox.showwarning("Missing", "Quiz title is required")
            return
        svc.create_quiz(title, desc, self.user["user_id"])
        self.admin_view.clear_quiz_form()
        self.refresh_quiz_list()
        messagebox.showinfo("Created", "Quiz created")

    def add_question(self):
        quiz_id = self._selected_quiz_id()
        if not quiz_id:
            messagebox.showwarning("Missing", "Select a quiz first")
            return
        text, options, correct_index = self.admin_view.question_form_data()
        if not text or any(not opt for opt in options):
            messagebox.showwarning("Missing", "Fill question and all options")
            return

        svc.add_question_with_options(quiz_id, text, options, correct_index)
        self.admin_view.clear_question_form()
        messagebox.showinfo("Added", "Question added")

    def load_quiz_choices(self):
        self.user_view.set_quiz_choices(svc.list_quizzes())

    def refresh_history(self):
        if not self.user:
            return
        attempts = svc.get_attempts_for_user(self.user["user_id"])
        self.user_view.set_history(attempts)

    def start_quiz(self):
        quiz_id = self.user_view.selected_quiz_id()
        if not quiz_id:
            messagebox.showwarning("Missing", "Select a quiz")
            return
        self.current_quiz = quiz_id
        self.questions = svc.get_quiz_questions_with_options(quiz_id)
        if not self.questions:
            messagebox.showinfo("Empty quiz", "This quiz has no questions yet.")
            return
        self.current_index = 0
        self.selections = [-1] * len(self.questions)
        self.user_view.set_selected_answer(-1)
        self.render_question()

    def render_question(self):
        if not self.questions or self.current_index < 0 or self.current_index >= len(self.questions):
            return
        row = self.questions[self.current_index]
        self.user_view.show_question(self.current_index, len(self.questions), row)
        saved_sel = self.selections[self.current_index]
        self.user_view.set_selected_answer(saved_sel if saved_sel != -1 else -1)

        if self.current_index == len(self.questions) - 1:
            self.user_view.set_nav_mode("submit")
        else:
            self.user_view.set_nav_mode("next")

    def next_or_submit(self):
        if not self.questions:
            messagebox.showwarning("No quiz", "Start a quiz first")
            return
        if self.current_index < 0 or self.current_index >= len(self.questions):
            messagebox.showwarning("Out of range", "Question index invalid, restarting quiz.")
            self.questions = []
            self.selections = []
            return

        selection = self.user_view.get_selected_answer()
        if selection == -1:
            messagebox.showwarning("Missing", "Select an answer")
            return

        if len(self.selections) < len(self.questions):
            self.selections = (self.selections + [-1] * len(self.questions))[: len(self.questions)]

        self.selections[self.current_index] = selection

        if self.current_index == len(self.questions) - 1:
            self.submit_quiz()
        else:
            self.current_index += 1
            self.user_view.set_selected_answer(-1)
            self.render_question()

    def submit_quiz(self):
        correct = 0
        total = len(self.questions)
        answers_to_store = []

        for idx, row in enumerate(self.questions):
            chosen_idx = self.selections[idx]
            chosen_opt = row["options"][chosen_idx]
            if chosen_opt.get("is_correct") == 1:
                correct += 1
            answers_to_store.append((row["question_id"], chosen_opt["option_id"]))

        score_pct = round((correct / total) * 100, 2)
        svc.record_attempt(self.current_quiz, self.user["user_id"], answers_to_store)

        messagebox.showinfo("Result", f"You scored {score_pct}% ({correct}/{total})")
        self.user_view.reset_question_area()
        self.selections = []
        self.questions = []
        self.current_quiz = None
        self.refresh_history()


if __name__ == "__main__":
    init_db()
    ensure_default_admin()
    svc.seed_sample_quiz()
    root = tk.Tk()
    default_font = ("Arial", 14)
    style = ttk.Style()
    style.configure("TLabel", font=default_font)
    style.configure("TButton", font=default_font)
    style.configure("TEntry", font=default_font)
    style.configure("TRadiobutton", font=default_font)
    style.configure("Treeview", font=("Arial", 13))
    style.configure("Treeview.Heading", font=("Arial", 13, "bold"))
    window_width = 450
    window_height = 350
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    center_x = int(screen_width / 2 - window_width / 2)
    center_y = int(screen_height / 2 - window_height / 2)
    root.geometry(f"{window_width}x{window_height}+{center_x}+{center_y}")
    root.minsize(400, 300)
    app = QuizApp(root)
    root.mainloop()