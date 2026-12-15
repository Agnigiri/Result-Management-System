# Result Management System

A desktop app for keeping student records, subject marks, and grades. Staff sign in before they can manage results.

## Run

```bash
python3 main.py
```

The app uses only the Python standard library (`tkinter` and `sqlite3`). Records are stored in `data/results.db`. Student data already in that file is kept; a `users` table is added on first launch of this version.

Create an account on the signup screen, then log in with your username or email.

The first launch still loads three sample students so the results screen has something to show. Delete them if you want an empty list; they are not added again.

## Folder structure

```
result-management-system/
  main.py                      Entry point
  data/results.db              SQLite database
  result_manager/
    app.py                     Window shell, session, logout, exit
    auth.py                    Password hashing and signup checks
    db.py                      Students, marks, users
    grades.py                  Grade bands
    theme.py                   Shared colors and widgets
    ui/
      __init__.py              Loads .ui.py screens
      login.ui.py              Login
      signup.ui.py             Signup
      dashboard.ui.py          Home after login
      student.ui.py            Student records
      marks.ui.py              Subject marks
      result.ui.py             Results and grades
```

## How grades work

Each subject is marked out of 100. A student passes only when every subject is 40 or above. The letter grade comes from the average. Any subject below 40 makes the overall result **F**.

| Average | Grade        |
|---------|--------------|
| 90–100  | A+           |
| 80–89   | A            |
| 70–79   | B+           |
| 60–69   | B            |
| 50–59   | C            |
| 40–49   | D            |
| Below 40, or any subject below 40 | F |
