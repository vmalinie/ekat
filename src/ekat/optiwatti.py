"""Optiwatti heating analysis: split, regression, and data loading."""

import argparse
import datetime as dt
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import logging

logger = logging.getLogger(__name__)

DATA = Path(__file__).parent.parent.parent / "data" / "optiwatti_weekly.csv"

REGIMES = {  # Positions in the 52-week series, summer weeks excluded at both ends
    "before": slice(7, 26),
    "after": slice(26, 49),
}

MONTHLY_MEAN_TEMP = [
    -8.4,
    -8.7,
    -4.7,
    1.2,
    7.8,
    13.6,
    16.7,
    14.6,
    9.5,
    3.2,
    -1.7,
    -5.5,
]  # FMI normals, Jan..Dec
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
E_MONTHLY = [
    415,
    427,
    758,
    1032,
    1481,
    1909,
    1538,
    1602,
    1683,
    983,
    707,
    449,
]  # Jul 2022 .. Jun 2023
E_MONTHLY_MONTHS = [7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5, 6]  # calendar month of each value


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
    Weeks above t_ref contribute x=0, not a negative demand. t_ref=17 is conventional value used in Finland,
    in my own data I handpicked t_ref=14."""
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


def fit_by_regime(df: pd.DataFrame, t_ref: float = 14.0) -> dict[str, tuple[float, float]]:
    """Fit performed during heating season before and after Optiwatti installment.
    t_ref is here my handpicked value of 14.0 degrees instead of conventional 17.0."""
    return {
        name: hdd_fit(df.iloc[win]["temp_c"].tolist(), df.iloc[win]["heat"].tolist(), t_ref)
        for name, win in REGIMES.items()
    }


def plot_weekly(df: pd.DataFrame, out: str = "weekly_usage_profile.png") -> None:
    """Bar chart of weekly consumption with mean temperature as a line (twin axes)."""
    fig, ax = plt.subplots(figsize=(11, 4.5))

    colors = ["#1171BE" if d.year == 2022 else "#DD5400" for d in df.index]
    ax.bar(df.index, df["kwh"], width=6, color=colors, edgecolor="black", linewidth=0.6)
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


def plot_scatter(df: pd.DataFrame, out: str = "scatter_regimes.png") -> None:
    """Scatter plot of weekly temperature and heating consumption before and after installing Optiwatti.
    Additionally, linear fits for both scatters."""
    fits = fit_by_regime(df)
    fig, ax = plt.subplots(figsize=(8, 5))

    for name, colour, label in [
        ("before", "#1171BE", "before Optiwatti"),
        ("after", "#DD5400", "with Optiwatti"),
    ]:
        sub = df.iloc[REGIMES[name]]
        t, y = sub["temp_c"].to_numpy(), sub["heat"].to_numpy()
        a, b = fits[name]

        tt = np.linspace(-20, 20, 100)
        ax.plot(tt, a + b * np.clip(14.0 - tt, 0.0, None), color=colour, lw=1.6)
        ax.scatter(t, y, color=colour, s=28, label=label, edgecolors="black", linewidths=0.6)

    ax.axhline(0, color="0.6", lw=0.8)
    ax.set_xlabel("Weekly temperature (°C)")
    ax.set_xlim(-15, 15)
    ax.set_ylabel("KWh/week")
    ax.set_ylim(0, 450)
    ax.set_title(
        "Heating energy vs temperature, \nbefore and after the smart heating system installment"
    )
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    logger.info("Figure 2 saved.")
    plt.close(fig)


def plot_monthly(
    heat_before: list[float],
    heat_after: list[float],
    year_base: float,
    out: str = "monthly_profile.png",
) -> None:
    """Measured monthly totals as points, modelled typical-year totals as dashed lines."""
    fig, ax = plt.subplots(figsize=(9, 4.5))
    months = np.arange(1, 13)

    ax.scatter(
        E_MONTHLY_MONTHS[:6],
        E_MONTHLY[:6],
        color="#1171BE",
        s=45,
        zorder=3,
        edgecolors="black",
        linewidths=0.5,
        label="measured, before Optiwatti",
    )
    ax.scatter(
        E_MONTHLY_MONTHS[6:],
        E_MONTHLY[6:],
        color="#DD5400",
        s=45,
        zorder=3,
        edgecolors="black",
        linewidths=0.5,
        label="measured, with",
    )

    ax.plot(
        months,
        year_base / 12 + np.asarray(heat_before),
        "-",
        color="#1171BE",
        lw=1.2,
        marker=".",
        ms=6,
        label="modelled, before Optiwatti",
    )
    ax.plot(
        months,
        year_base / 12 + np.asarray(heat_after),
        "-",
        color="#DD5400",
        lw=1.2,
        marker=".",
        ms=6,
        label="modelled, with",
    )

    ax.set_xticks(months)
    ax.set_xticklabels(
        ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    )
    ax.set_ylim(400, 2200)
    ax.set_xlabel("month")
    ax.set_ylabel("kWh/kk")
    ax.set_title("Monthly electricity consumption profile")
    ax.legend(loc="upper right", bbox_to_anchor=(0.95, 1.0), fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    logger.info("Figure 3 saved.")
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
    df = df.assign(heat=heat)

    print(f"base {base:.1f} kWh/week")

    for name, (a, b) in fit_by_regime(df).items():
        n = len(df.iloc[REGIMES[name]])
        print(
            f"{name:6s} (n={n:2d}):  a={a:7.2f}  b={b:6.2f} kWh/degC-week  = {b / 168 * 1000:.0f} W/degC"
        )

    plot_weekly(df)
    plot_scatter(df)

    # --- monthly profile
    avg_days = 52 / 12 * 7  # 30.33 days in an average month
    heat_before: list[float] = []
    heat_after: list[float] = []

    fits = fit_by_regime(df)

    for t_norm, days in zip(MONTHLY_MEAN_TEMP, DAYS_IN_MONTH):
        for (a, b), bucket in ((fits["before"], heat_before), (fits["after"], heat_after)):
            weekly = a + b * max(0.0, 14.0 - t_norm)  # kWh/week at this month's normal
            bucket.append(max(0.0, weekly) * 52 / 12 * days / avg_days)  # -> kWh/month

    year_base = base * 52
    year_heat_before, year_heat_after = sum(heat_before), sum(heat_after)
    year_tot_before = year_base + year_heat_before
    year_tot_after = year_base + year_heat_after

    print(f"yearly base {year_base:.1f} kWh")
    print(f"before: heating {year_heat_before:6.0f} kWh | total {year_tot_before:6.0f} kWh")
    print(f"after: heating {year_heat_after:6.0f} kWh | total {year_tot_after:6.0f} kWh")
    print(
        f"saving: heating {100 * (year_heat_before - year_heat_after) / year_heat_before:.1f} % "
        f"| total {100 * (year_tot_before - year_tot_after) / year_tot_before:.1f} %"
    )

    plot_monthly(heat_before, heat_after, year_base)


if __name__ == "__main__":
    main()
