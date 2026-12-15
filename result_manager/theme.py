"""Shared colors, fonts, and widgets for RMS screens."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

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
        "nav": (NAV, "#cbd5e1", "#334155"),
        "secondary": (WHITE, INK, "#f8fafc"),
        "ghost": (NAVY, "#94a3b8", "#1e293b"),
    }
    bg, fg, active = styles[kind]
    highlight = ACCENT if kind == "primary" else LINE
    if kind == "nav":
        highlight = NAV
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=active,
        activeforeground=WHITE if kind in {"primary", "nav"} else fg,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=highlight,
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


def labeled_entry(parent, label, variable, width=18, show=""):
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
        show=show,
    )
    entry.pack(fill="x", ipady=6, pady=(4, 0))
    return holder, entry


def apply_tree_style(root: tk.Tk) -> None:
    style = ttk.Style(root)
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
    style.configure("TCombobox", padding=6, arrowsize=14)


def center_window(window: tk.Tk, width: int, height: int) -> None:
    window.update_idletasks()
    x = max(0, (window.winfo_screenwidth() - width) // 2)
    y = max(0, (window.winfo_screenheight() - height) // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")
