def hs_percent(kills: int, headshots: int) -> float:
    if kills == 0:
        return 0.0

    return round(headshots / kills * 100, 2)