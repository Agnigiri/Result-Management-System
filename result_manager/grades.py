"""Grade calculation for subject marks out of 100."""

from __future__ import annotations

PASS_MARK = 40

# Inclusive lower bound, letter, remark. Checked from highest to lowest.
_BANDS = (
    (90, "A+", "Outstanding"),
    (80, "A", "Excellent"),
    (70, "B+", "Very Good"),
    (60, "B", "Good"),
    (50, "C", "Satisfactory"),
    (40, "D", "Pass"),
)


def format_mark(value: float | None) -> str:
    if value is None:
        return "—"
    number = float(value)
    if number.is_integer():
        return str(int(number))
    return f"{number:.1f}"


def parse_score(text: str) -> float:
    try:
        value = float(text.strip())
    except ValueError as exc:
        raise ValueError("Enter a numeric score.") from exc
    if value < 0 or value > 100:
        raise ValueError("Score must be between 0 and 100.")
    return round(value, 1)


def letter_grade(average: float) -> tuple[str, str]:
    for minimum, grade, remark in _BANDS:
        if average >= minimum:
            return grade, remark
    return "F", "Fail"


def summarize(scores: list[float]) -> dict[str, object]:
    """Return totals, grade, and pass/fail for one student's scores."""
    if not scores:
        return {
            "subject_count": 0,
            "total": 0.0,
            "average": None,
            "lowest": None,
            "grade": "—",
            "remark": "No marks entered",
            "status": "No marks",
        }

    total = float(sum(scores))
    average = total / len(scores)
    lowest = float(min(scores))
    grade, remark = letter_grade(average)
    if lowest < PASS_MARK:
        grade = "F"
        remark = "Fail"
        status = "Fail"
    else:
        status = "Pass"

    return {
        "subject_count": len(scores),
        "total": total,
        "average": average,
        "lowest": lowest,
        "grade": grade,
        "remark": remark,
        "status": status,
    }
