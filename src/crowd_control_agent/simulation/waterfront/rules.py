"""Directional admission by physical endpoint. Also used in SDK Python 3.7."""
ACTIONS = ("u0","u1","u2","u3a","u3b","u4")
DIRECTIONAL = ("u2","u3a","u3b","u4")
SPLIT = ("u3a","u3b","u4")


def admission(action, ch, side, second):
    if action == "sym30":
        return ch not in ("N", "S") or not 0 <= second < 600 or second % 60 < 30
    if action in ("east40", "west40"):
        if ch not in ("N","S") or not 0 <= second < 600:
            return True
        preferred = side == (0 if action == "east40" else 1)
        return second % 60 < (40 if preferred else 20)
    if action not in ACTIONS and action != "open":
        raise ValueError(action)
    if action == "open" or not 0 <= second < 600:
        return True
    t = second % 120
    if ch in ("N", "S"):
        if action in SPLIT:
            return side == int(ch == "N") and t < (30 if ch == "S" and action != "u3b" else 60)
        return t < 60
    if action == "u1":
        return ch not in ("5", "7") or side == int(ch == "5")
    if action in DIRECTIONAL:
        if ch in ("4", "5", "8"):
            return side == 1
        if ch == "6":
            return side == 0 and t < 60
        if ch == "7":
            return action != "u4" and side == 0 and t >= 60
        if ch == "9" and action == "u4":
            return side == 0 and t >= 60
    return True


def controlled(ch, name, side):
    if ch == "7":
        return name == ("BC_Ramp07_1" if side == 0 else "BC_Ramp07_3")
    return ch in ("4", "5", "6", "8", "9", "N", "S")
