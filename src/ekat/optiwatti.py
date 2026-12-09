"""Optiwatti heating analysis: split, regression, and data loading."""

import argparse
import datetime as dt
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import logging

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
    if len(temps) != len(heat):
        raise ValueError(f"Input length mismatch: temps has {len(temps)}, heat has {len(heat)}")

    x = [max(0, t_ref - t) for t in temps]
    n = len(x)
    x_bar = sum(x) / n
    y_bar = sum(heat) / n
    dx = [v - x_bar for v in x]
    dy = [v - y_bar for v in heat]
    b = sum(p * q for p, q in zip(dx, dy)) / sum(p * p for p in dx)
    a = y_bar - b * x_bar
    return a, b


def plot_weekly(df: pd.DataFrame, out: str = "weekly_usage_profile.png") -> None:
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


def _iso_date(value: str) -> dt.date:
    """Convert yyyy-mm-dd to a date, or fail with an argparse-style message."""
    try:
        return dt.date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"expected YYY-MM-DD, got {value!r}") from exc


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        prog="ekat",
        description="Split weekly consumption into base and heating, then fit a temperature model",
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DATA,
        metavar="CSV",
        help="weekly series with columns week, date, kwh, temp_c (default: %(default)s)",
    )
    parser.add_argument(
        "--start",
        type=_iso_date,
        metavar="YYYY-MM-DD",
        help="first date to include (not supported yet)",
    )
    parser.add_argument(
        "--end",
        type=_iso_date,
        metavar="YYYY-MM-DD",
        help="last date to include (not supported yet)",
    )
    parser.add_argument(
        "--t-ref",
        type=float,
        default=17.0,
        help="degree-day reference temperature (default: %(default)s)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    """Run the analysis from the command line."""

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    args = parse_args(argv)

    if args.start is not None or args.end is not None:
        raise SystemExit(
            "--start/--end are not supported yet: base consumption and the heating split "
            "are defined over the full series in the input file. Run without them."
        )
    try:
        df = pd.read_csv(args.input, parse_dates=["date"]).set_index("date")
    except FileNotFoundError:
        raise SystemExit(f"Error: Data file {args.input} not found.")

    gaps = df.index.to_series().diff().dt.days.iloc[1:]
    if len(df) != 52 or (gaps != 7).any():
        raise SystemExit(
            f"expected 52 contiguous weekly rows, found {len(df)} (gaps: {sorted(set(gaps) - {7})})"
        )
    # if args.start is not None:
    #    df = df[df.index >= pd.Timestamp(args.start)]
    # if args.end is not None:
    #    df = df[df.index <= pd.Timestamp(args.end)]

    logger.info(
        "Loaded %d weeks (%s ... %s)", len(df), df.index.min().date(), df.index.max().date()
    )

    kwh, temps = df["kwh"].tolist(), df["temp_c"].tolist()

    base = base_consumption(kwh)
    heat = heating_split(kwh, base)
    a, b = hdd_fit(temps, heat, t_ref=args.t_ref)
    print(
        f"base {base:.1f} kWh/week | heating {sum(heat):.0f} kWh ({100 * sum(heat) / sum(kwh):.0f} %)"
    )
    print(f"fit  a={a:.1f}  b={b:.2f} kWh/degC-week  = {b / 168 * 1000:.0f} W/degC")

    plot_weekly(df)


if __name__ == "__main__":
    main()
