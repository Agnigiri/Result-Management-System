"""Home dashboard after login."""

from __future__ import annotations

import tkinter as tk

from result_manager.theme import (
    ACCENT,
    BG,
    DANGER,
    FONT,
    FONT_SECTION,
    FONT_SM,
    FONT_TITLE,
    INK,
    LINE,
    MUTED,
    OK,
    WHITE,
    button,
)


class DashboardPage(tk.Frame):
    def __init__(self, master, app) -> None:
        super().__init__(master, bg=BG)
        self.app = app
        self.greeting = tk.StringVar(value="Dashboard")
        self.students = tk.StringVar(value="0")
        self.passed = tk.StringVar(value="0")
        self.failed = tk.StringVar(value="0")
        self.unmarked = tk.StringVar(value="0")

        wrap = tk.Frame(self, bg=BG)
        wrap.pack(fill="both", expand=True, padx=24, pady=20)
        tk.Label(wrap, textvariable=self.greeting, bg=BG, fg=INK, font=FONT_SECTION).pack(
            anchor="w"
        )
        tk.Label(
            wrap,
            text="A snapshot of student records stored in this app.",
            bg=BG,
            fg=MUTED,
            font=FONT_SM,
        ).pack(anchor="w", pady=(2, 16))

        stats = tk.Frame(wrap, bg=BG)
        stats.pack(fill="x")
        self._stat(stats, "Students", self.students, INK).pack(
            side="left", expand=True, fill="x", padx=(0, 10)
        )
        self._stat(stats, "Passed", self.passed, OK).pack(
            side="left", expand=True, fill="x", padx=(0, 10)
        )
        self._stat(stats, "Failed", self.failed, DANGER).pack(
            side="left", expand=True, fill="x", padx=(0, 10)
        )
        self._stat(stats, "No marks", self.unmarked, MUTED).pack(
            side="left", expand=True, fill="x"
        )

        actions = tk.Frame(wrap, bg=WHITE, highlightthickness=1, highlightbackground=LINE)
        actions.pack(fill="x", pady=(18, 0))
        inner = tk.Frame(actions, bg=WHITE)
        inner.pack(fill="x", padx=16, pady=16)
        tk.Label(inner, text="Shortcuts", bg=WHITE, fg=INK, font=FONT).pack(anchor="w")
        row = tk.Frame(inner, bg=WHITE)
        row.pack(anchor="w", pady=(12, 0))
        button(row, "Students", lambda: self.app.show("students"), "primary").pack(
            side="left"
        )
        button(row, "Marks", lambda: self.app.show("marks")).pack(side="left", padx=8)
        button(row, "Results", lambda: self.app.show("results")).pack(side="left")

    def _stat(self, parent, label, variable, color):
        card = tk.Frame(parent, bg=WHITE, highlightthickness=1, highlightbackground=LINE)
        tk.Label(card, text=label, bg=WHITE, fg=MUTED, font=FONT_SM).pack(
            anchor="w", padx=16, pady=(14, 0)
        )
        tk.Label(card, textvariable=variable, bg=WHITE, fg=color, font=FONT_TITLE).pack(
            anchor="w", padx=16, pady=(4, 16)
        )
        return card

    def refresh(self) -> None:
        user = self.app.current_user or {}
        name = user.get("name") or "there"
        self.greeting.set(f"Hello, {name}")
        overview = self.app.db.result_overview()
        self.students.set(str(overview["students"]))
        self.passed.set(str(overview["passed"]))
        self.failed.set(str(overview["failed"]))
        self.unmarked.set(str(overview["unmarked"]))
