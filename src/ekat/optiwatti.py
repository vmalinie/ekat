def base_consumption(e_weekly: list[float], n_weeks: int = 8) -> float:
    """Return mean weekly consumption over the first n_weeks (Assumed non-heating period)."""
    window = e_weekly[0:n_weeks]
    return sum(window) / len(window)


# def heating_split(e_weekly: list[float], base: float, n_weeks: int = 8) -> list[float]: ...
# def hdd_fit(temps: list[float], heat: list[float], t_ref: float = 17.0) -> tuple[float, float]: ...
# def load_weekly(path) -> tuple[list[float], list[float]]:
