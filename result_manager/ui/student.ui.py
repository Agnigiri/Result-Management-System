"""Student records screen."""

from __future__ import annotations

import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from result_manager.theme import (
    ACCENT,
    BG,
    FONT,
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


class StudentsPage(tk.Frame):
    def __init__(self, master, app) -> None:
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
