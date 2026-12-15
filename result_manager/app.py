"""Application shell: authentication, navigation, logout, and exit."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from result_manager.db import Database
from result_manager.theme import (
    ACCENT,
    ACCENT_ACTIVE,
    BG,
    FONT_BOLD,
    FONT_SM,
    FONT_TITLE,
    LINE,
    MUTED,
    NAV,
    NAVY,
    WHITE,
    apply_tree_style,
    button,
    center_window,
)
from result_manager.ui import (
    DashboardPage,
    LoginPage,
    MarksPage,
    ResultsPage,
    SignupPage,
    StudentsPage,
)


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Result Management System")
        self.configure(bg=BG)
        self.minsize(980, 640)
        self.db = Database()
        self.current_user: dict | None = None
        self.protocol("WM_DELETE_WINDOW", self.confirm_exit)
        center_window(self, 1120, 720)
        apply_tree_style(self)
        self._build_auth()
        self._build_workspace()
        self.show_login()

    def _build_auth(self) -> None:
        self.auth_host = tk.Frame(self, bg=BG)
        self.login_page = LoginPage(self.auth_host, self)
        self.signup_page = SignupPage(self.auth_host, self)
        for page in (self.login_page, self.signup_page):
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

    def _build_workspace(self) -> None:
        self.workspace = tk.Frame(self, bg=BG)

        header = tk.Frame(self.workspace, bg=NAVY, height=72)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="Result Management System",
            bg=NAVY,
            fg=WHITE,
            font=FONT_TITLE,
        ).pack(side="left", padx=24, pady=18)
        self.signed_in = tk.StringVar(value="")
        tk.Label(
            header,
            textvariable=self.signed_in,
            bg=NAVY,
            fg="#94a3b8",
            font=FONT_SM,
        ).pack(side="right", padx=24)

        body = tk.Frame(self.workspace, bg=BG)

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
            ("dashboard", "Dashboard"),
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

        session = tk.Frame(nav, bg=NAV)
        session.pack(side="bottom", fill="x", padx=16, pady=20)
        button(session, "Log out", self.confirm_logout, "secondary").pack(fill="x")
        button(session, "Exit", self.confirm_exit, "danger").pack(fill="x", pady=(8, 0))

        content = tk.Frame(body, bg=BG)
        content.pack(side="left", fill="both", expand=True)
        self.pages = {
            "dashboard": DashboardPage(content, self),
            "students": StudentsPage(content, self),
            "marks": MarksPage(content, self),
            "results": ResultsPage(content, self),
        }
        for page in self.pages.values():
            page.place(relx=0, rely=0, relwidth=1, relheight=1)

        status = tk.Frame(
            self.workspace,
            bg=WHITE,
            height=36,
            highlightthickness=1,
            highlightbackground=LINE,
        )
        status.pack(fill="x", side="bottom")
        status.pack_propagate(False)
        self.status = tk.StringVar(value="Ready")
        tk.Label(
            status, textvariable=self.status, bg=WHITE, fg=MUTED, font=FONT_SM
        ).pack(side="left", padx=16, pady=6)
        body.pack(fill="both", expand=True)

    def show_login(self) -> None:
        self.workspace.pack_forget()
        self.auth_host.pack(fill="both", expand=True)
        self.login_page.lift()
        self.login_page.reset()
        self.title("Result Management System — Log in")

    def show_signup(self) -> None:
        self.workspace.pack_forget()
        self.auth_host.pack(fill="both", expand=True)
        self.signup_page.lift()
        self.signup_page.reset()
        self.title("Result Management System — Sign up")

    def enter_workspace(self, user: dict) -> None:
        self.current_user = user
        self.auth_host.pack_forget()
        self.workspace.pack(fill="both", expand=True)
        self.signed_in.set(f"Signed in as {user['name']}")
        self.set_status(f"Welcome, {user['name']}.")
        self.title("Result Management System")
        self.show("dashboard")

    def show(self, name: str) -> None:
        if self.current_user is None:
            self.show_login()
            return
        self.pages[name].lift()
        self.pages[name].refresh()
        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.configure(bg=ACCENT, fg=WHITE, activebackground=ACCENT_ACTIVE)
            else:
                btn.configure(bg=NAV, fg="#cbd5e1", activebackground="#334155")

    def set_status(self, text: str) -> None:
        self.status.set(text)

    def confirm_logout(self) -> None:
        if not messagebox.askyesno(
            "Log out",
            "Log out and return to the login page?",
            parent=self,
        ):
            return
        self.logout()

    def logout(self) -> None:
        self.current_user = None
        self.signed_in.set("")
        self.set_status("Ready")
        self.show_login()

    def confirm_exit(self) -> None:
        if not messagebox.askyesno(
            "Exit",
            "Close Result Management System?",
            parent=self,
        ):
            return
        self.close()

    def close(self) -> None:
        self.db.close()
        self.destroy()
