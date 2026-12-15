PASS_MARK = 50


def letter(percentage: float) -> str:
    """Grade a percentage from 0 to 100: return A, B, C or F."""
    if percentage >= 80:
        return "A"
    if percentage >= 65:
        return "B"
    if percentage >= PASS_MARK:
        return "C"
    return "F"


def passed(percentage: float) -> bool:
    """Return True if the percentage is at or above the pass mark."""
    return percentage >= PASS_MARK


def add_bonus(percentage: float, bonus: float) -> float:
    """Return percentage plus bonus, capped at 100."""
    return min(100.0, percentage + bonus)
