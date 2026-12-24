"""R4 probe admission by direction and elapsed control seconds."""

ACTIONS_V3 = ("u0", "u1", "u2", "u3", "u4", "u5")


def controlled(ch, name, side):
    if ch == "7":
        return name == ("BC_Ramp07_1" if side == 0 else "BC_Ramp07_3")
    return ch in ("4", "5", "6", "8", "9", "N", "S", "CY")


def admission(action, ch, side, second):
    if action == "open" or not 0 <= second < 600:
        return True
    if action not in ACTIONS_V3:
        raise ValueError(action)
    if ch in ("N", "S"):
        if action == "u0":
            return second % 120 < 60
        return second % 60 < (20 if action in ("u4", "u5") else 30)
    if action in ("u2", "u3", "u4", "u5"):
        if ch in ("5", "6"):
            return side == 1
        if ch == "4":
            return side == (1 if action in ("u3", "u5") else 0)
        if ch == "7":
            return side == 0
    return True
