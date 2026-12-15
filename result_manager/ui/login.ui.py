"""Login screen."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from result_manager.theme import (
    ACCENT,
    BG,
    FONT,
    FONT_SECTION,
    FONT_SM,
    FONT_TITLE,
    INK,
    LINE,
    MUTED,
    NAVY,
    WHITE,
    button,
    labeled_entry,
)


class LoginPage(tk.Frame):
    def __init__(self, master, app) -> None:
        super().__init__(master, bg=BG)
        self.app = app
        self.identifier = tk.StringVar()
        self.password = tk.StringVar()

        left = tk.Frame(self, bg=NAVY, width=380)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        tk.Label(
            left,
            text="Result Management System",
            bg=NAVY,
            fg=WHITE,
            font=FONT_TITLE,
            wraplength=300,
            justify="left",
        ).pack(anchor="w", padx=36, pady=(72, 12))
        tk.Label(
            left,
            text="Sign in to record students, marks, and grades.",
            bg=NAVY,
            fg="#94a3b8",
            font=FONT,
            wraplength=300,
            justify="left",
        ).pack(anchor="w", padx=36)

        card = tk.Frame(self, bg=WHITE, highlightthickness=1, highlightbackground=LINE)
        card.place(relx=0.62, rely=0.5, anchor="center", width=420)

        inner = tk.Frame(card, bg=WHITE)
        inner.pack(fill="both", expand=True, padx=32, pady=32)
        tk.Label(inner, text="Welcome back", bg=WHITE, fg=INK, font=FONT_SECTION).pack(
            anchor="w"
        )
        tk.Label(
            inner,
            text="Use your username or email.",
            bg=WHITE,
            fg=MUTED,
            font=FONT_SM,
        ).pack(anchor="w", pady=(4, 16))

        user_box, self.user_entry = labeled_entry(
            inner, "Username or email", self.identifier, 32
        )
        user_box.pack(fill="x")
        pass_box, self.pass_entry = labeled_entry(
            inner, "Password", self.password, 32, show="•"
        )
        pass_box.pack(fill="x", pady=(12, 18))
        self.pass_entry.bind("<Return>", lambda _e: self.submit())

        button(inner, "Log in", self.submit, "primary").pack(fill="x")
        link = tk.Button(
            inner,
            text="Need an account? Create one",
            command=self.app.show_signup,
            bg=WHITE,
            fg=ACCENT,
            activebackground=WHITE,
            activeforeground=ACCENT,
            relief="flat",
            bd=0,
            font=FONT_SM,
            cursor="pointinghand",
        )
        link.pack(anchor="w", pady=(16, 0))

    def reset(self) -> None:
        self.identifier.set("")
        self.password.set("")
        self.user_entry.focus_set()

    def submit(self) -> None:
        username = self.identifier.get().strip()
        password = self.password.get()
        if not username or not password:
            messagebox.showwarning(
                "Missing details",
                "Enter your username or email and password.",
                parent=self.app,
            )
            return
        user = self.app.db.authenticate(username, password)
        if user is None:
            messagebox.showerror(
                "Sign-in failed",
                "Those details do not match an account.",
                parent=self.app,
            )
            return
        self.password.set("")
        self.app.enter_workspace(user)
