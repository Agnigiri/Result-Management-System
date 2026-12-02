# Result Management System

A desktop app for keeping student records, subject marks, and grades.

## Run

```bash
python3 main.py
```

The app uses only the Python standard library (`tkinter` and `sqlite3`). Records are stored in `data/results.db`.

The first launch loads three sample students so the results screen has something to show. Delete them if you want an empty list; they are not added again.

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
