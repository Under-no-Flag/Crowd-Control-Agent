"""R4 draft pilot admission, shared with the embedded Python 3.7 worker."""
try:
    from .rules import admission as _base_admission, controlled
except ImportError:
    from rules import admission as _base_admission, controlled

ACTIONS_V2 = ("u0", "east40", "west40", "sym30", "u1", "u2", "u3b", "split_ns60")
__all__ = ("ACTIONS_V2", "admission", "controlled")


def admission(action, ch, side, second):
    if action == "split_ns60":
        if ch in ("N", "S") and 0 <= second < 600:
            return side == int(ch == "N") and second % 60 < 30
        return True
    return _base_admission(action, ch, side, second)
