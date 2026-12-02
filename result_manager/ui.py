"""Tkinter interface for the result management system."""

from __future__ import annotations

import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from result_manager.db import Database
from result_manager.grades import format_mark, parse_score, summarize

BG = "#f1f5f9"
INK = "#0f172a"
MUTED = "#475569"
LINE = "#e2e8f0"
WHITE = "#ffffff"
NAVY = "#0f172a"
NAV = "#1e293b"
ACCENT = "#2563eb"
ACCENT_ACTIVE = "#1d4ed8"
DANGER = "#b91c1c"
DANGER_BG = "#fef2f2"
OK = "#15803d"
FONT = ("Helvetica", 13)
FONT_SM = ("Helvetica", 12)
FONT_BOLD = ("Helvetica", 13, "bold")
FONT_TITLE = ("Helvetica", 20, "bold")
FONT_SECTION = ("Helvetica", 18, "bold")


def button(parent, text, command, kind="secondary"):
    styles = {
        "primary": (ACCENT, WHITE, ACCENT_ACTIVE),
        "danger": (DANGER_BG, DANGER, "#fee2e2"),
        "secondary": (WHITE, INK, "#f8fafc"),
    }
    bg, fg, active = styles[kind]
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=active,
        activeforeground=fg,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=LINE if kind != "primary" else ACCENT,
        highlightcolor=ACCENT,
        padx=12,
        pady=6,
        font=FONT_BOLD,
        cursor="pointinghand",
    )


def clear_tree(tree: ttk.Treeview) -> None:
    children = tree.get_children()
    if children:
        tree.delete(*children)


def labeled_entry(parent, label, variable, width=18):
    holder = tk.Frame(parent, bg=WHITE)
    tk.Label(holder, text=label, bg=WHITE, fg=MUTED, font=FONT_SM).pack(anchor="w")
    entry = tk.Entry(
        holder,
        textvariable=variable,
        width=width,
        font=FONT,
        relief="flat",
        bg="#f8fafc",
        fg=INK,
        insertbackground=INK,
        highlightthickness=1,
        highlightbackground=LINE,
        highlightcolor=ACCENT,
    )
    entry.pack(fill="x", ipady=6, pady=(4, 0))
    return holder, entry


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Result Management System")
        self.configure(bg=BG)
        self.minsize(980, 640)
        self.db = Database()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._center(1120, 720)
        self._style_trees()
        self._build()
        self.show("students")

    def _center(self, width: int, height: int) -> None:
        self.update_idletasks()
        x = max(0, (self.winfo_screenwidth() - width) // 2)
        y = max(0, (self.winfo_screenheight() - height) // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _style_trees(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Results.Treeview",
            background=WHITE,
            fieldbackground=WHITE,
            foreground=INK,
            rowheight=30,
            font=FONT_SM,
            borderwidth=0,
        )
        style.configure(
            "Results.Treeview.Heading",
            background="#e2e8f0",
            foreground=INK,
            font=("Helvetica", 12, "bold"),
            relief="flat",
        )
        style.map(
            "Results.Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", INK)],
        )
        style.configure(
            "TCombobox",
            padding=6,
            arrowsize=14,
        )

    def _build(self) -> None:
        header = tk.Frame(self, bg=NAVY, height=72)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="Result Management System",
            bg=NAVY,
            fg=WHITE,
            font=FONT_TITLE,
        ).pack(side="left", padx=24, pady=18)
        tk.Label(
            header,
            text="Students, marks, and grades",
            bg=NAVY,
            fg="#94a3b8",
            font=FONT_SM,
        ).pack(side="left", pady=22)

        body = tk.Frame(self, bg=BG)

        nav = tk.Frame(body, bg=NAV, width=200)
        nav.pack(side="left", fill="y")
        nav.pack_propagate(False)
        tk.Label(
            nav,
            text="MENU",
            bg=NAV,
            fg="#64748b",
            font=("Helvetica", 11, "bold"),
        ).pack(anchor="w", padx=22, pady=(22, 8))

        self.nav_buttons: dict[str, tk.Button] = {}
        for key, label in (
            ("students", "Students"),
            ("marks", "Marks"),
            ("results", "Results"),
        ):
            btn = tk.Button(
                nav,
                text=label,
                command=lambda name=key: self.show(name),
                bg=NAV,
                fg="#cbd5e1",
                activebackground="#334155",
                activeforeground=WHITE,
                relief="flat",
                bd=0,
                anchor="w",
                padx=22,
                pady=10,
                font=FONT_BOLD,
                cursor="pointinghand",
            )
            btn.pack(fill="x")
            self.nav_buttons[key] = btn

        content = tk.Frame(body, bg=BG)
        content.pack(side="left", fill="both", expand=True)
        self.pages = {
            "students": StudentsPage(content, self),
            "marks": MarksPage(content, self),
            "results": ResultsPage(content, self),
        }
        for page in self.pages.values():
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

        status = tk.Frame(self, bg=WHITE, height=36, highlightthickness=1, highlightbackground=LINE)
        status.pack(fill="x", side="bottom")
        status.pack_propagate(False)
        self.status = tk.StringVar(value="Ready")
        tk.Label(status, textvariable=self.status, bg=WHITE, fg=MUTED, font=FONT_SM).pack(
            side="left", padx=16, pady=6
        )
        body.pack(fill="both", expand=True)

    def show(self, name: str) -> None:
        self.pages[name].lift()
        self.pages[name].refresh()
        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.configure(bg=ACCENT, fg=WHITE, activebackground=ACCENT_ACTIVE)
            else:
                btn.configure(bg=NAV, fg="#cbd5e1", activebackground="#334155")

    def set_status(self, text: str) -> None:
        self.status.set(text)

    def _on_close(self) -> None:
        self.db.close()
        self.destroy()


class StudentsPage(tk.Frame):
    def __init__(self, master, app: App) -> None:
        super().__init__(master, bg=BG)
        self.app = app
        self.db = app.db
        self.selected_id: int | None = None
        self.roll = tk.StringVar()
        self.name = tk.StringVar()
        self.class_name = tk.StringVar()
        self.search = tk.StringVar()

        wrap = tk.Frame(self, bg=BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=20)
        tk.Label(wrap, text="Students", bg=BG, fg=INK, font=FONT_SECTION).pack(anchor="w")
        tk.Label(
            wrap,
            text="Add a student, then enter marks from the Marks menu.",
            bg=BG,
            fg=MUTED,
            font=FONT_SM,
        ).pack(anchor="w", pady=(2, 12))

        card = tk.Frame(wrap, bg=WHITE, highlightthickness=1, highlightbackground=LINE)
        card.pack(fill="x")
        form = tk.Frame(card, bg=WHITE)
        form.pack(fill="x", padx=16, pady=16)
        roll_box, self.roll_entry = labeled_entry(form, "Roll number", self.roll, 16)
        name_box, name_entry = labeled_entry(form, "Full name", self.name, 28)
        class_box, class_entry = labeled_entry(form, "Class", self.class_name, 16)
        for entry in (self.roll_entry, name_entry, class_entry):
            entry.bind("<Return>", lambda _event: self.save_student())
        roll_box.pack(side="left", padx=(0, 12))
        name_box.pack(side="left", padx=(0, 12), fill="x", expand=True)
        class_box.pack(side="left")

        actions = tk.Frame(card, bg=WHITE)
        actions.pack(fill="x", padx=16, pady=(0, 16))
        button(actions, "Add student", self.add_student, "primary").pack(side="left")
        button(actions, "Update", self.update_student).pack(side="left", padx=8)
        button(actions, "Delete", self.delete_student, "danger").pack(side="left")
        button(actions, "Clear", self.clear_form).pack(side="left", padx=8)

        tools = tk.Frame(wrap, bg=BG)
        tools.pack(fill="x", pady=(16, 8))
        tk.Label(tools, text="Search", bg=BG, fg=MUTED, font=FONT_SM).pack(side="left")
        tk.Entry(
            tools,
            textvariable=self.search,
            font=FONT,
            width=32,
            relief="flat",
            bg=WHITE,
            highlightthickness=1,
            highlightbackground=LINE,
            highlightcolor=ACCENT,
        ).pack(side="left", padx=8, ipady=4)

        table_card = tk.Frame(wrap, bg=WHITE, highlightthickness=1, highlightbackground=LINE)
        table_card.pack(fill="both", expand=True)
        columns = ("roll", "name", "class")
        self.tree = ttk.Treeview(
            table_card,
            columns=columns,
            show="headings",
            style="Results.Treeview",
        )
        self.tree.heading("roll", text="Roll number")
        self.tree.heading("name", text="Name")
        self.tree.heading("class", text="Class")
        self.tree.column("roll", width=140, anchor="w")
        self.tree.column("name", width=320, anchor="w")
        self.tree.column("class", width=160, anchor="w")
        scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        scroll.pack(side="right", fill="y", pady=8, padx=(0, 8))
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.tag_configure("odd", background="#f8fafc")
        self.tree.tag_configure("even", background=WHITE)
        self.search.trace_add("write", lambda *_: self.reload())

    def refresh(self) -> None:
        self.reload()

    def reload(self) -> None:
        selected = self.selected_id
        clear_tree(self.tree)
        for index, student in enumerate(self.db.list_students(self.search.get())):
            stripe = "odd" if index % 2 else "even"
            self.tree.insert(
                "",
                "end",
                iid=str(student["id"]),
                values=(student["roll_no"], student["name"], student["class_name"]),
                tags=(stripe,),
            )
        if selected is not None and self.tree.exists(str(selected)):
            self.tree.selection_set(str(selected))
            self.tree.focus(str(selected))

    def on_select(self, _event=None) -> None:
        selection = self.tree.selection()
        if not selection:
            return
        self.selected_id = int(selection[0])
        roll, name, class_name = self.tree.item(selection[0], "values")
        self.roll.set(roll)
        self.name.set(name)
        self.class_name.set(class_name)

    def _read_form(self) -> tuple[str, str, str] | None:
        roll = self.roll.get().strip()
        name = self.name.get().strip()
        class_name = self.class_name.get().strip()
        if not roll or not name or not class_name:
            messagebox.showwarning(
                "Missing details",
                "Roll number, name, and class are required.",
                parent=self.app,
            )
            return None
        if len(roll) > 20 or len(name) > 80 or len(class_name) > 40:
            messagebox.showwarning(
                "Too long",
                "Keep the roll number under 20 characters, the name under 80, and the class under 40.",
                parent=self.app,
            )
            return None
        return roll, name, class_name

    def save_student(self) -> None:
        if self.selected_id is None:
            self.add_student()
        else:
            self.update_student()

    def add_student(self) -> None:
        values = self._read_form()
        if not values:
            return
        try:
            self.db.add_student(*values)
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate roll number",
                "A student with that roll number already exists.",
                parent=self.app,
            )
            return
        self.clear_form()
        self.reload()
        self.app.set_status(f"Added {values[1]}.")

    def update_student(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo(
                "Select a student",
                "Choose a student in the list before updating.",
                parent=self.app,
            )
            return
        values = self._read_form()
        if not values:
            return
        try:
            self.db.update_student(self.selected_id, *values)
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate roll number",
                "Another student already uses that roll number.",
                parent=self.app,
            )
            return
        self.reload()
        self.app.set_status(f"Updated {values[1]}.")

    def delete_student(self) -> None:
        if self.selected_id is None:
            messagebox.showinfo(
                "Select a student",
                "Choose a student in the list before deleting.",
                parent=self.app,
            )
            return
        name = self.name.get().strip() or "this student"
        if not messagebox.askyesno(
            "Delete student",
            f"Delete {name} and all of their marks?",
            parent=self.app,
        ):
            return
        self.db.delete_student(self.selected_id)
        self.clear_form()
        self.reload()
        self.app.set_status(f"Deleted {name}.")

    def clear_form(self) -> None:
        self.selected_id = None
        self.roll.set("")
        self.name.set("")
        self.class_name.set("")
        selection = self.tree.selection()
        if selection:
            self.tree.selection_remove(selection)
        self.roll_entry.focus_set()


class MarksPage(tk.Frame):
    def __init__(self, master, app: App) -> None:
        super().__init__(master, bg=BG)
        self.app = app
        self.db = app.db
        self.students: list[dict] = []
        self.subject = tk.StringVar()
        self.score = tk.StringVar()
        self.student_var = tk.StringVar()
        self.summary = tk.StringVar(value="Choose a student to enter marks.")

        wrap = tk.Frame(self, bg=BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=20)
        tk.Label(wrap, text="Marks", bg=BG, fg=INK, font=FONT_SECTION).pack(anchor="w")
        tk.Label(
            wrap,
            text="Each subject is scored out of 100. Saving the same subject again replaces the mark.",
            bg=BG,
            fg=MUTED,
            font=FONT_SM,
        ).pack(anchor="w", pady=(2, 12))

        card = tk.Frame(wrap, bg=WHITE, highlightthickness=1, highlightbackground=LINE)
        card.pack(fill="x")
        inner = tk.Frame(card, bg=WHITE)
        inner.pack(fill="x", padx=16, pady=16)

        tk.Label(inner, text="Student", bg=WHITE, fg=MUTED, font=FONT_SM).grid(
            row=0, column=0, sticky="w"
        )
        self.student_combo = ttk.Combobox(
            inner,
            textvariable=self.student_var,
            state="readonly",
            width=42,
            font=FONT,
        )
        self.student_combo.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 12))
        self.student_combo.bind("<<ComboboxSelected>>", lambda _e: self.load_marks())

        subject_box, self.subject_entry = labeled_entry(inner, "Subject", self.subject, 24)
        score_box, self.score_entry = labeled_entry(inner, "Score (0–100)", self.score, 10)
        subject_box.grid(row=2, column=0, sticky="ew", padx=(0, 12))
        score_box.grid(row=2, column=1, sticky="ew")
        inner.columnconfigure(0, weight=1)

        actions = tk.Frame(card, bg=WHITE)
        actions.pack(fill="x", padx=16, pady=(0, 16))
        button(actions, "Save mark", self.save_mark, "primary").pack(side="left")
        button(actions, "Remove mark", self.remove_mark, "danger").pack(side="left", padx=8)
        self.score_entry.bind("<Return>", lambda _e: self.save_mark())

        tk.Label(wrap, textvariable=self.summary, bg=BG, fg=INK, font=FONT_BOLD).pack(
            anchor="w", pady=(14, 8)
        )

        table_card = tk.Frame(wrap, bg=WHITE, highlightthickness=1, highlightbackground=LINE)
        table_card.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(
            table_card,
            columns=("subject", "score"),
            show="headings",
            style="Results.Treeview",
        )
        self.tree.heading("subject", text="Subject")
        self.tree.heading("score", text="Score")
        self.tree.column("subject", width=280, anchor="w")
        self.tree.column("score", width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=8, pady=8)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.tag_configure("odd", background="#f8fafc")
        self.tree.tag_configure("even", background=WHITE)

    def refresh(self) -> None:
        previous = self.current_student_id()
        self.students = self.db.list_students()
        labels = [
            f"{student['roll_no']}  ·  {student['name']}  ·  {student['class_name']}"
            for student in self.students
        ]
        self.student_combo["values"] = labels
        if not self.students:
            self.student_var.set("")
            clear_tree(self.tree)
            self.summary.set("Add a student before entering marks.")
            return
        index = 0
        if previous is not None:
            for position, student in enumerate(self.students):
                if student["id"] == previous:
                    index = position
                    break
        self.student_combo.current(index)
        self.load_marks()

    def current_student_id(self) -> int | None:
        index = self.student_combo.current()
        if index < 0 or index >= len(self.students):
            return None
        return int(self.students[index]["id"])

    def load_marks(self) -> None:
        student_id = self.current_student_id()
        clear_tree(self.tree)
        if student_id is None:
            self.summary.set("Choose a student to enter marks.")
            return
        marks = self.db.marks_for_student(student_id)
        scores = []
        for index, mark in enumerate(marks):
            scores.append(float(mark["score"]))
            self.tree.insert(
                "",
                "end",
                iid=str(mark["id"]),
                values=(mark["subject"], format_mark(mark["score"])),
                tags=("odd" if index % 2 else "even",),
            )
        summary = summarize(scores)
        if summary["average"] is None:
            self.summary.set("No marks yet for this student.")
            return
        self.summary.set(
            f"Total {format_mark(summary['total'])} / {summary['subject_count'] * 100}"
            f"    Average {summary['average']:.1f}"
            f"    Grade {summary['grade']}"
            f"    {summary['status']}"
        )

    def on_select(self, _event=None) -> None:
        selection = self.tree.selection()
        if not selection:
            return
        subject, score = self.tree.item(selection[0], "values")
        self.subject.set(subject)
        self.score.set(score)

    def save_mark(self) -> None:
        student_id = self.current_student_id()
        if student_id is None:
            messagebox.showinfo("No student", "Add a student first.", parent=self.app)
            return
        subject = " ".join(self.subject.get().split())
        if not subject:
            messagebox.showwarning("Missing subject", "Enter a subject name.", parent=self.app)
            return
        if len(subject) > 40:
            messagebox.showwarning(
                "Too long",
                "Keep the subject name under 40 characters.",
                parent=self.app,
            )
            return
        try:
            score = parse_score(self.score.get())
        except ValueError as exc:
            messagebox.showwarning("Invalid score", str(exc), parent=self.app)
            return
        self.db.set_mark(student_id, subject, score)
        self.score.set("")
        self.subject.set("")
        self.load_marks()
        self.subject_entry.focus_set()
        self.app.set_status(f"Saved {subject}: {format_mark(score)}.")

    def remove_mark(self) -> None:
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo(
                "Select a mark",
                "Choose a subject in the list before removing it.",
                parent=self.app,
            )
            return
        subject = self.tree.item(selection[0], "values")[0]
        if not messagebox.askyesno(
            "Remove mark",
            f"Remove the {subject} mark?",
            parent=self.app,
        ):
            return
        self.db.delete_mark(int(selection[0]))
        self.load_marks()
        self.app.set_status(f"Removed {subject}.")


class ResultsPage(tk.Frame):
    def __init__(self, master, app: App) -> None:
        super().__init__(master, bg=BG)
        self.app = app
        self.db = app.db
        self.search = tk.StringVar()
        self.class_var = tk.StringVar(value="All")
        self._sort_desc: dict[str, bool] = {}

        wrap = tk.Frame(self, bg=BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=20)

        tk.Label(wrap, text="Results", bg=BG, fg=INK, font=FONT_SECTION).pack(anchor="w")
        tk.Label(
            wrap,
            text="Pass requires 40 or above in every subject. One mark below 40 makes the overall grade F.",
            bg=BG,
            fg=MUTED,
            font=FONT_SM,
        ).pack(anchor="w", pady=(2, 12))

        tools = tk.Frame(wrap, bg=BG)
        tools.pack(fill="x", pady=(0, 10))
        tk.Label(tools, text="Search", bg=BG, fg=MUTED, font=FONT_SM).pack(side="left")
        tk.Entry(
            tools,
            textvariable=self.search,
            width=28,
            font=FONT,
            relief="flat",
            bg=WHITE,
            highlightthickness=1,
            highlightbackground=LINE,
            highlightcolor=ACCENT,
        ).pack(side="left", padx=(8, 16), ipady=4)
        tk.Label(tools, text="Class", bg=BG, fg=MUTED, font=FONT_SM).pack(side="left")
        self.class_combo = ttk.Combobox(
            tools,
            textvariable=self.class_var,
            state="readonly",
            width=16,
            font=FONT,
        )
        self.class_combo.pack(side="left", padx=8)
        self.class_combo.bind("<<ComboboxSelected>>", lambda _e: self.reload())

        panes = tk.Frame(wrap, bg=BG)
        panes.pack(fill="both", expand=True)
        panes.columnconfigure(0, weight=3)
        panes.columnconfigure(1, weight=1)
        panes.rowconfigure(0, weight=1)

        table_card = tk.Frame(panes, bg=WHITE, highlightthickness=1, highlightbackground=LINE)
        table_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        columns = ("roll", "name", "class", "subjects", "total", "average", "grade", "result")
        self.tree = ttk.Treeview(
            table_card,
            columns=columns,
            show="headings",
            style="Results.Treeview",
        )
        headings = {
            "roll": "Roll",
            "name": "Name",
            "class": "Class",
            "subjects": "Subjects",
            "total": "Total",
            "average": "Average",
            "grade": "Grade",
            "result": "Result",
        }
        widths = {
            "roll": 80,
            "name": 180,
            "class": 100,
            "subjects": 80,
            "total": 80,
            "average": 80,
            "grade": 70,
            "result": 90,
        }
        for column in columns:
            self.tree.heading(
                column,
                text=headings[column],
                command=lambda col=column: self.sort_by(col),
            )
            anchor = "w" if column in {"roll", "name", "class", "result"} else "center"
            self.tree.column(column, width=widths[column], anchor=anchor)
        scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        scroll.pack(side="right", fill="y", pady=8, padx=(0, 8))
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.tag_configure("odd", background="#f8fafc")
        self.tree.tag_configure("even", background=WHITE)
        self.tree.tag_configure("pass", foreground=OK)
        self.tree.tag_configure("fail", foreground=DANGER)
        self.tree.tag_configure("empty", foreground=MUTED)

        detail = tk.Frame(panes, bg=WHITE, highlightthickness=1, highlightbackground=LINE)
        detail.grid(row=0, column=1, sticky="nsew")
        self.detail_name = tk.StringVar(value="Subject breakdown")
        self.detail_meta = tk.StringVar(value="Select a student.")
        self.detail_grade = tk.StringVar(value="")
        tk.Label(
            detail, textvariable=self.detail_name, bg=WHITE, fg=INK, font=FONT_BOLD, wraplength=240, justify="left"
        ).pack(anchor="w", padx=16, pady=(16, 2))
        tk.Label(
            detail, textvariable=self.detail_meta, bg=WHITE, fg=MUTED, font=FONT_SM, wraplength=240, justify="left"
        ).pack(anchor="w", padx=16)
        self.detail_grade_label = tk.Label(
            detail, textvariable=self.detail_grade, bg=WHITE, fg=INK, font=FONT_SECTION
        )
        self.detail_grade_label.pack(anchor="w", padx=16, pady=(10, 8))
        self.detail_marks = tk.Frame(detail, bg=WHITE)
        self.detail_marks.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.footer = tk.StringVar(value="")
        tk.Label(wrap, textvariable=self.footer, bg=BG, fg=MUTED, font=FONT_SM).pack(
            anchor="w", pady=(10, 0)
        )
        self.search.trace_add("write", lambda *_: self.reload())

    def refresh(self) -> None:
        classes = ["All", *self.db.list_classes()]
        self.class_combo["values"] = classes
        if self.class_var.get() not in classes:
            self.class_var.set("All")
        self.reload()

    def reload(self) -> None:
        selected = self.tree.selection()
        selected_id = selected[0] if selected else None
        clear_tree(self.tree)
        rows = self.db.results(self.search.get(), self.class_var.get())
        averages = []
        passed = 0
        graded = 0
        for index, row in enumerate(rows):
            status = str(row["status"])
            if status == "Pass":
                tag = "pass"
                passed += 1
                graded += 1
                averages.append(float(row["average"]))
            elif status == "Fail":
                tag = "fail"
                graded += 1
                averages.append(float(row["average"]))
            else:
                tag = "empty"
            stripe = "odd" if index % 2 else "even"
            average = "—" if row["average"] is None else f"{row['average']:.1f}"
            self.tree.insert(
                "",
                "end",
                iid=str(row["id"]),
                values=(
                    row["roll_no"],
                    row["name"],
                    row["class_name"],
                    row["subject_count"],
                    format_mark(row["total"]) if row["subject_count"] else "—",
                    average,
                    row["grade"],
                    status,
                ),
                tags=(stripe, tag),
            )
        if selected_id and self.tree.exists(selected_id):
            self.tree.selection_set(selected_id)
            self.tree.focus(selected_id)
            self.on_select()
        elif rows:
            first = str(rows[0]["id"])
            self.tree.selection_set(first)
            self.tree.focus(first)
            self.on_select()
        else:
            self._show_empty_detail()

        count = f"{len(rows)} student{'s' if len(rows) != 1 else ''}"
        if not rows:
            self.footer.set("No students match this search.")
            return
        if not graded:
            self.footer.set(f"{count}    ·    no marks entered yet")
            return
        mean = sum(averages) / len(averages)
        rate = passed / graded * 100
        self.footer.set(
            f"{count}    ·    {passed} passed    ·    pass rate {rate:.0f}%"
            f"    ·    mean average {mean:.1f}"
        )

    def sort_by(self, column: str) -> None:
        numeric = {"subjects", "total", "average"}
        descending = self._sort_desc.get(column, False)

        def key(item: str):
            value = self.tree.set(item, column)
            if column in numeric:
                try:
                    return float(value)
                except ValueError:
                    return -1.0
            return value.lower()

        items = list(self.tree.get_children(""))
        items.sort(key=key, reverse=descending)
        for index, item in enumerate(items):
            self.tree.move(item, "", index)
            status = self.tree.set(item, "result")
            stripe = "odd" if index % 2 else "even"
            tone = {"Pass": "pass", "Fail": "fail"}.get(status, "empty")
            self.tree.item(item, tags=(stripe, tone))
        self._sort_desc[column] = not descending

    def on_select(self, _event=None) -> None:
        selection = self.tree.selection()
        if not selection:
            self._show_empty_detail()
            return
        student_id = int(selection[0])
        values = self.tree.item(selection[0], "values")
        self.detail_name.set(values[1])
        self.detail_meta.set(f"{values[0]}  ·  {values[2]}")
        self.detail_grade.set(f"{values[6]}   {values[7]}")
        tone = {"Pass": OK, "Fail": DANGER}.get(values[7], INK)
        self.detail_grade_label.configure(fg=tone)
        for child in self.detail_marks.winfo_children():
            child.destroy()
        marks = self.db.marks_for_student(student_id)
        if not marks:
            tk.Label(
                self.detail_marks,
                text="No marks entered.",
                bg=WHITE,
                fg=MUTED,
                font=FONT_SM,
            ).pack(anchor="w")
            return
        for mark in marks:
            row = tk.Frame(self.detail_marks, bg=WHITE)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=mark["subject"], bg=WHITE, fg=INK, font=FONT_SM).pack(side="left")
            tk.Label(
                row,
                text=format_mark(mark["score"]),
                bg=WHITE,
                fg=OK if mark["score"] >= 40 else DANGER,
                font=FONT_BOLD,
            ).pack(side="right")

    def _show_empty_detail(self) -> None:
        self.detail_name.set("Subject breakdown")
        self.detail_meta.set("Select a student to see each mark.")
        self.detail_grade.set("")
        for child in self.detail_marks.winfo_children():
            child.destroy()


def main() -> None:
    app = App()
    app.mainloop()
