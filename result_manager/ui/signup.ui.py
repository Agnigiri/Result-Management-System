"""Signup screen."""

from __future__ import annotations

import sqlite3
import tkinter as tk
from tkinter import messagebox

from result_manager.auth import validate_signup
from result_manager.theme import (
    ACCENT,
    BG,
    FONT_SECTION,
    FONT_SM,
    INK,
    LINE,
    MUTED,
    WHITE,
    button,
    labeled_entry,
)


class SignupPage(tk.Frame):
    def __init__(self, master, app) -> None:
        super().__init__(master, bg=BG)
        self.app = app
        self.name = tk.StringVar()
        self.username = tk.StringVar()
        self.email = tk.StringVar()
        self.password = tk.StringVar()
        self.confirm = tk.StringVar()

        card = tk.Frame(self, bg=WHITE, highlightthickness=1, highlightbackground=LINE)
        card.place(relx=0.5, rely=0.5, anchor="center", width=480)

        inner = tk.Frame(card, bg=WHITE)
        inner.pack(fill="both", expand=True, padx=32, pady=28)
        tk.Label(inner, text="Create an account", bg=WHITE, fg=INK, font=FONT_SECTION).pack(
            anchor="w"
        )
        tk.Label(
            inner,
            text="Staff accounts can manage students and results.",
            bg=WHITE,
            fg=MUTED,
            font=FONT_SM,
        ).pack(anchor="w", pady=(4, 16))

        name_box, self.name_entry = labeled_entry(inner, "Full name", self.name, 36)
        name_box.pack(fill="x")
        user_box, _ = labeled_entry(inner, "Username", self.username, 36)
        user_box.pack(fill="x", pady=(10, 0))
        email_box, _ = labeled_entry(inner, "Email", self.email, 36)
        email_box.pack(fill="x", pady=(10, 0))
        pass_box, _ = labeled_entry(inner, "Password", self.password, 36, show="•")
        pass_box.pack(fill="x", pady=(10, 0))
        confirm_box, confirm_entry = labeled_entry(
            inner, "Confirm password", self.confirm, 36, show="•"
        )
        confirm_box.pack(fill="x", pady=(10, 18))
        confirm_entry.bind("<Return>", lambda _e: self.submit())

        button(inner, "Create account", self.submit, "primary").pack(fill="x")
        link = tk.Button(
            inner,
            text="Already have an account? Log in",
            command=self.app.show_login,
            bg=WHITE,
            fg=ACCENT,
            activebackground=WHITE,
            activeforeground=ACCENT,
            relief="flat",
            bd=0,
            font=FONT_SM,
            cursor="pointinghand",
        )
        link.pack(anchor="w", pady=(14, 0))

    def reset(self) -> None:
        self.name.set("")
        self.username.set("")
        self.email.set("")
        self.password.set("")
        self.confirm.set("")
        self.name_entry.focus_set()

    def submit(self) -> None:
        error = validate_signup(
            self.name.get(),
            self.username.get(),
            self.email.get(),
            self.password.get(),
            self.confirm.get(),
        )
        if error:
            messagebox.showwarning("Check the form", error, parent=self.app)
            return
        username = self.username.get().strip()
        email = self.email.get().strip()
        if self.app.db.username_taken(username):
            messagebox.showerror(
                "Username taken",
                "Choose a different username.",
                parent=self.app,
            )
            return
        if self.app.db.email_taken(email):
            messagebox.showerror(
                "Email in use",
                "An account already uses that email.",
                parent=self.app,
            )
            return
        try:
            self.app.db.add_user(
                self.name.get(),
                username,
                email,
                self.password.get(),
            )
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Could not create account",
                "That username or email is already registered.",
                parent=self.app,
            )
            return
        messagebox.showinfo(
            "Account created",
            "You can now log in with your username or email.",
            parent=self.app,
        )
        self.app.show_login()
        self.app.login_page.identifier.set(username)
        self.app.login_page.pass_entry.focus_set()
