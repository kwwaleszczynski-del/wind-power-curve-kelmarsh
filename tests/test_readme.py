from pathlib import Path

import pandas as pd

from wind_power_curve import readme
from wind_power_curve.pipeline import longest_stops

ROOT = Path(__file__).resolve().parents[1]


def test_readme_is_the_rendering_of_the_template():
    # every result figure of the README comes from results/; regenerate with `python -m wind_power_curve readme`
    rendered = readme.render(ROOT / "results", ROOT / "README.template.md")
    assert (ROOT / "README.md").read_text(encoding="utf-8") == rendered
    assert "{{" not in rendered


def test_formats():
    assert readme.fmt(0.0123, "pct1") == "1.2 %"
    assert readme.fmt(-0.0004, "spct1") == "0.0 %"
    assert readme.fmt(0.031, "spct1") == "+3.1 %"
    assert readme.fmt(-0.04, "deg1") == "0.0°"
    assert readme.fmt(-12.4, "sint") == "-12"
    assert readme.fmt(4641.0, "int") == "4,641"


def test_longest_stops_merge_turbines_stopped_together():
    t = pd.Timestamp("2018-10-23 01:47", tz="UTC")
    status = pd.DataFrame({
        "turbine": [1, 2, 3, 3], "start": [t, t, t + pd.Timedelta("2D"), t + pd.Timedelta("2D")],
        "end": [t + pd.Timedelta("10D"), t + pd.Timedelta("11D"), t + pd.Timedelta("3D"), t + pd.Timedelta("3D")],
        "status": "Stop", "code": 1, "message": ["Overvoltage", "Overvoltage", "Manual stop", "Manual stop"],
        "iec_category": ["Out of Electrical Specification"] * 2 + ["Scheduled Maintenance"] * 2})
    out = longest_stops(status)
    assert out["turbines"].tolist() == ["T1 T2", "T3"]  # the duplicate T3 row is dropped
    assert out["days"].tolist() == [11.0, 1.0]
