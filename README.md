# Quiz Builder Application

A desktop quiz management system built with Python and Tkinter that allows administrators to create quizzes and users to take them.

## Features

### Admin Features
- Create and manage multiple quizzes
- Add questions with multiple choice options
- Define correct answers for each question
- View all created quizzes in a clean interface

### User Features
- Browse available quizzes
- Take quizzes with interactive question flow
- Submit answers and receive instant scoring
- View quiz attempt history with scores and timestamps
- Track performance over time

### General Features
- Role-based authentication (Admin/User)
- SQLite database for persistent storage
- Modern, responsive Tkinter UI
- Automatic window centering and resizing
- Sample quiz data for testing

## Project Structure

```
Quiz/
├── src/
│   ├── app.py              # Main application entry point
│   ├── db.py               # Database initialization and connection
│   ├── services.py         # Business logic and data operations
│   └── views/
│       ├── admin_view.py   # Admin interface components
│       └── user_view.py    # User interface components
├── data/
│   └── quiz.db             # SQLite database file
├── README.md               # Project documentation
```

## Requirements

- Python 3.7+
- tkinter (usually included with Python)
- sqlite3 (included with Python)

## Installation

1. Clone or download this repository:
```bash
git clone <repository-url>
cd Quiz
```

2. Ensure you have Python 3.7 or higher installed:
```bash
python --version
```

3. No additional packages need to be installed. The application uses only Python standard library modules.

## Usage

### Running the Application

```bash
python src/app.py
```

### First Time Setup

The application automatically:
- Creates the SQLite database if it doesn't exist
- Sets up all required tables
- Creates a default admin account (username: "admin")
- Seeds a sample quiz with 5 questions

### Login

1. Enter a username
2. Select a role (Admin or User)
3. Click "Login"

**Note:** If the username exists, you'll be logged in with the existing role. New usernames will create new accounts.

### Admin Workflow

1. **Login as Admin:**
   - Username: `admin` (or create a new admin account)
   - Role: Admin

2. **Create a Quiz:**
   - Enter quiz title and description
   - Click "Create Quiz"

3. **Add Questions:**
   - Select a quiz from the list
   - Enter question text
   - Provide 4 answer options
   - Select the correct answer using radio buttons
   - Click "Add Question"

### User Workflow

1. **Login as User:**
   - Username: any username
   - Role: User

2. **Take a Quiz:**
   - Select a quiz from the dropdown menu
   - Click "Start Quiz"
   - Read each question and select an answer
   - Click "Next" to proceed or "Submit" on the last question
   - View your score in the popup

3. **View History:**
   - Your quiz attempts are automatically displayed in the "Quiz History" table
   - Shows quiz title, score, and timestamp for each attempt

## Database

The application uses SQLite for data persistence. The database file is located at `data/quiz.db`.

## Development

### Key Components

- **app.py**: Main application class, handles UI flow and user interactions
- **db.py**: Database connection and schema initialization
- **services.py**: Data access layer with CRUD operations
- **admin_view.py**: Admin interface with quiz/question management
- **user_view.py**: User interface for taking quizzes and viewing history

### Adding Features

To extend the application:
1. Add new database tables in `db.py`'s `init_db()` function
2. Create service functions in `services.py` for data operations
3. Update UI components in the appropriate view file
4. Wire up the functionality in `app.py`

## Troubleshooting

### Database Issues
If you encounter database errors, you can reset the database by deleting `data/quiz.db`. The application will recreate it on next startup.

### Import Errors
Make sure you run the application from the project root directory:
```bash
cd /path/to/Quiz
python src/app.py
```

### UI Not Displaying Correctly
The application uses Tkinter with ttk widgets. Ensure your Python installation includes tkinter:
```bash
python -m tkinter
```

## License

This project is open source and available for educational purposes.

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.
