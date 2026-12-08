"""Optiwatti heating analysis: split, regression, and data loading."""

import csv
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


DATA = Path(__file__).parent.parent.parent / "data" / "optiwatti_weekly.csv"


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


def load_weekly(path: Path) -> tuple[list[float], list[float]]:
    """Read the weekly series and return (kwh, temp_c) as a two float lists."""
    kwh: list[float] = []
    temps: list[float] = []
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            kwh.append(float(row["kwh"]))
            temps.append(float(row["temp_c"]))
    return kwh, temps


def plot_weekly(df: pd.DataFrame, out: str = "weekly.png") -> None:
    """Bar chart of weekly consumption with mean temperature as a line (twin axes)."""
    fig, ax = plt.subplots(figsize=(11, 4.5))

    colors = ["#1171BE" if d.year == 2022 else "#DD5400" for d in df.index]
    ax.bar(df.index, df["kwh"], width=6, color=colors)
    ax.set_ylabel("kwh/week", color="#1171BE")
    ax.tick_params(axis="y", colors="#1171BE")
    ax.set_xlabel("2022-2023")

    ax2 = ax.twinx()
    ax2.plot(df.index, df["temp_c"], color="black", lw=1.8)
    ax2.set_ylabel("°C", color="black")
    ax2.set_ylim(-15, 20)

    ax.set_title(
        "Weekly electricity consumption and mean temperature.\n"
        "Different colorbars represent times before and after Optiwatti installment."
    )
    ax.figure.tight_layout()
    ax.figure.savefig(out, dpi=150)
    logger.info("Figure saved.")
    plt.close(fig)


if __name__ == "__main__":
    if not DATA.exists():
        sys.exit("Error: Data file (optiwatti_weekly.csv) not found.")

    df = pd.read_csv(DATA, parse_dates=["date"]).set_index("date")
    kwh, temps = df["kwh"].tolist(), df["temp_c"].tolist()

    logging.info("Loaded data")

    base = base_consumption(kwh)
    heat = heating_split(kwh, base)
    a, b = hdd_fit(temps, heat)
    print(
        f"base {base:.1f} kWh/week | heating {sum(heat):.0f} kWh ({100 * sum(heat) / sum(kwh):.0f} %)"
    )
    print(f"fit  a={a:.1f}  b={b:.2f} kWh/degC-week  = {b / 168 * 1000:.0f} W/degC")

    plot_weekly(df)
