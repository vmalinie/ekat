def base_consumption(e_weekly: list[float], n_weeks: int = 8) -> float:
    """Return mean weekly consumption over the first n_weeks (Assumed non-heating period)."""
    window = e_weekly[0:n_weeks]
    return sum(window) / len(window)


def heating_split(e_weekly: list[float], base: float, n_weeks: int = 8) -> list[float]:
    """Return heating-related consumption. Total consumption minus the non-heating base,
    with the first n_weeks forced to zero: the base is estimated from those weeks,
    so their residual is not signal."""
    heat = [value - base for value in e_weekly]
    return [0.0] * n_weeks + heat[n_weeks:]


def hdd_fit(temps: list[float], heat: list[float], t_ref: float = 17.0) -> tuple[float, float]:
    """Return fit of heating consumption against heating-degree days.
    Model heat_i=a+b*max(0, t_ref-t_i), fitted by ordinary least squares over weekly data.
    Returns (intercept a [kwh/week], slope b [kwh/degC-week]).
    Weeks above t_ref contribute x=0, not a negative demand."""
    x = [max(0, t_ref - t) for t in temps]
    n = len(x)
    x_bar = sum(x) / n
    y_bar = sum(heat) / n
    dx = [v - x_bar for v in x]
    dy = [v - y_bar for v in heat]
    b = sum(p * q for p, q in zip(dx, dy)) / sum(p * p for p in dx)
    a = y_bar - b * x_bar
    return a, b


# def load_weekly(path) -> tuple[list[float], list[float]]:
