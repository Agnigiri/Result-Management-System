"""Load screens named with the .ui.py convention."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_UI_DIR = Path(__file__).resolve().parent


def _load(name: str):
    module_name = f"result_manager.ui.{name}"
    existing = sys.modules.get(module_name)
    if existing is not None:
        return existing
    path = _UI_DIR / f"{name}.ui.py"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


login = _load("login")
signup = _load("signup")
dashboard = _load("dashboard")
student = _load("student")
marks = _load("marks")
result = _load("result")

LoginPage = login.LoginPage
SignupPage = signup.SignupPage
DashboardPage = dashboard.DashboardPage
StudentsPage = student.StudentsPage
MarksPage = marks.MarksPage
ResultsPage = result.ResultsPage


def main() -> None:
    from result_manager.app import App

    app = App()
    app.mainloop()
