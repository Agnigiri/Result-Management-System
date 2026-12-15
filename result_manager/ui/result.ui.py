"""Results screen."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from result_manager.grades import format_mark
from result_manager.theme import (
    ACCENT,
    BG,
    DANGER,
    FONT,
    FONT_BOLD,
    FONT_SECTION,
    FONT_SM,
    INK,
    LINE,
    MUTED,
    OK,
    WHITE,
    clear_tree,
)


class ResultsPage(tk.Frame):
    def __init__(self, master, app) -> None:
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
            detail,
            textvariable=self.detail_name,
            bg=WHITE,
            fg=INK,
            font=FONT_BOLD,
            wraplength=240,
            justify="left",
        ).pack(anchor="w", padx=16, pady=(16, 2))
        tk.Label(
            detail,
            textvariable=self.detail_meta,
            bg=WHITE,
            fg=MUTED,
            font=FONT_SM,
            wraplength=240,
            justify="left",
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
            tk.Label(row, text=mark["subject"], bg=WHITE, fg=INK, font=FONT_SM).pack(
                side="left"
            )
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
