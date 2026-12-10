import pytest
import pandas as pd

from ekat.optiwatti import (
    DATA,
    base_consumption,
    fit_by_regime,
    hdd_fit,
    heating_split,
)


def test_base_consumption():
    e_weekly = [97, 78, 97, 125, 89, 106, 89, 83]

    base = base_consumption(e_weekly)

    assert base == pytest.approx(95.5, abs=0.1)


def test_heating_split():
    e_weekly = [97, 78, 97, 125, 89, 106, 89, 83, 173, 196]

    base = base_consumption(e_weekly)
    heat = heating_split(e_weekly, base)

    assert heat[:8] == pytest.approx([0.0] * 8)
    assert len(heat) == len(e_weekly)
    assert heat[8:] == pytest.approx([v - base for v in e_weekly[8:]])


def test_hdd_fit():
    temps = [12, 7, 2]
    heat = [60, 120, 180]

    (a, b) = hdd_fit(temps, heat)

    assert (a, b) == pytest.approx((0.0, 12.0))


def test_hdd_fit_length_mismatch():
    temps = [12, 7, 2]
    heat = [60, 120, 180, 240]

    with pytest.raises(ValueError, match="length"):
        hdd_fit(temps, heat)


def test_fit_by_regime():
    df = pd.read_csv(DATA, parse_dates=["date"]).set_index("date")
    kwh = df["kwh"].tolist()
    df = df.assign(heat=heating_split(kwh, base_consumption(kwh)))
    fits = fit_by_regime(df)
    assert fits["before"] == pytest.approx((-14.96, 16.96), abs=0.05)
    assert fits["after"] == pytest.approx((-22.24, 15.02), abs=0.05)


# def test_deliberately_wrong_base_consumption():
#    e_weekly = [97, 78, 97, 125, 89, 106, 89, 83]
#
#    base = base_consumption(e_weekly)
#
#   assert base == pytest.approx(0.0)

# from ekat.optiwatti import parse_args
