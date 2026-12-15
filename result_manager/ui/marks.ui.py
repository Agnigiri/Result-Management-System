"""Marks entry screen."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from result_manager.grades import format_mark, parse_score, summarize
from result_manager.theme import (
    BG,
    FONT,
    FONT_BOLD,
    FONT_SECTION,
    FONT_SM,
    INK,
    LINE,
    MUTED,
    WHITE,
    button,
    clear_tree,
    labeled_entry,
)


class MarksPage(tk.Frame):
    def __init__(self, master, app) -> None:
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
