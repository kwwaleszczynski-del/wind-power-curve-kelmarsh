"""README.md from README.template.md and the tables in results/: every result figure of the README is written by code.

Placeholders in the template:

    {{name|kind}}   a value of ``figures(results_dir)``; kind: f0-f3 (decimals), int (thousands separated),
                    sint (signed int), pct0, pct1, pct2 (x 100, " %"), spct1 (signed), deg1 (signed, "°"), text
    {{table:name}}  a Markdown table built by one of the ``table_*`` functions

Method parameters (thresholds, ranges) come from the code constants, so the text cannot drift from what runs.
The test suite checks that README.md is the rendering of the template with the committed results/.

Usage:
    python -m wind_power_curve readme            # write README.md
    python -m wind_power_curve readme --check    # exit 1 if README.md is not what the template renders to
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from wind_power_curve.cleaning import SIGNAL_CHANGE, STATES
from wind_power_curve.performance import (
    LOSS_STATES,
    MIN_NEIGHBOURS,
    PARTIAL_LOAD_KW,
    SECTOR_DEG,
    UNDERPERFORMANCE_THRESHOLD,
    WINTER,
    YAW_BOOTSTRAP,
)
from wind_power_curve.power_curve import MM92_CURVE, RATED_KW, aep_rayleigh, interpolate

PLACEHOLDER = re.compile(r"\{\{\s*([\w:]+)\s*(?:\|\s*(\w+)\s*)?\}\}")
PRE_YEAR, STEP_YEAR = SIGNAL_CHANGE.year - 1, SIGNAL_CHANGE.year + 1  # last year before / first full year after
DISAGREE = 0.02  # power curve vs neighbour index difference worth a sentence
ALARMS_INCONCLUSIVE = 5  # anemometer alarms within an episode that make its power curve check unreliable
YAW_WELL_DETERMINED_DEG = 3.0  # width of the 5-95 % interval
YAW_AGREE_DEG = 1.0
# wind-wake-aware-verification, static yaw misalignment against the neighbours' nacelle positions, 2017 [deg]
WAKE_AWARE_2017 = {1: 2.4, 3: 4.1, 5: 0.0, 6: 0.2}


def _signed(text: str) -> str:
    """'+0.0' / '-0.0' -> '0.0': a rounded zero has no sign."""
    return text[1:] if text[1:].replace("0", "").replace(".", "") in ("", " %", "°") else text


def fmt(v, kind: str | None) -> str:
    if kind in (None, "text"):
        return str(v)
    if kind == "sint":
        return _signed(f"{v:+,.0f}")
    if kind in ("f0", "f1", "f2", "f3"):
        return f"{v:.{kind[1]}f}"
    if kind == "int":
        return f"{v:,.0f}"
    if kind in ("pct0", "pct1", "pct2"):
        return f"{100 * v:.{kind[3]}f} %"
    if kind == "spct1":
        return _signed(f"{100 * v:+.1f} %")
    if kind == "deg1":
        return _signed(f"{v:+.1f}°")
    raise ValueError(f"unknown format {kind!r}")


def _names(turbines) -> str:
    names = [f"T{t}" for t in turbines]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _article(number: str) -> str:
    """'a' or 'an' before a number written in digits (an 8-day, an 11-day, an 18-day)."""
    return "an" if number.startswith("8") or number in ("11", "18") else "a"


def _plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def _month_span(start: str, end: str) -> str:
    a, b = pd.Period(start, "M"), pd.Period(end, "M")
    return (f"{a.strftime('%b %Y')} - {b.strftime('%b %Y')}" if a.year != b.year
            else f"{a.strftime('%b')} - {b.strftime('%b %Y')}")


def _md(header: list[str], rows: list[list]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


class Results:
    """The tables of one run, read once."""

    def __init__(self, res: Path):
        self.run = json.loads((res / "run.json").read_text())
        self.baseline = self.run["baseline_year"]
        self.years = self.run["years"]
        read = lambda name, **kw: pd.read_csv(res / name, **kw)
        self.annual = read("annual_index.csv", index_col=["turbine", "year"])
        self.monthly = read("monthly_index.csv")
        self.signal = read("wind_speed_signal.csv", index_col="turbine")
        self.year_effect = read("year_effect.csv", index_col="year")
        self.baselines = read("baseline_sensitivity.csv", index_col="year")
        self.trend = read("trend_index_nb.csv", index_col="turbine")
        self.episodes = read("underperformance_episodes.csv")
        self.noise = read("index_noise.csv", index_col="turbine")
        self.alarms = read("anemometer_alarms.csv")
        self.yaw = read("yaw_misalignment.csv", dtype={"year": str})
        self.losses = read("lost_energy.csv", index_col=["turbine", "year"])
        self.stops = read("longest_stops.csv", parse_dates=["start", "end"])
        self.aep = read("aep_vs_catalogue.csv")
        self.ref = read(f"reference_curves_{self.baseline}.csv")
        self.turbines = sorted(self.annual.index.get_level_values("turbine").unique())

    def alarms_between(self, turbine: int, start: str, end: str) -> int:
        a = self.alarms[self.alarms["turbine"].eq(turbine)]
        return int(a.loc[(a["month"] >= start) & (a["month"] <= end), "alarms"].sum())

    def s12(self, turbine: int, year: int) -> float:
        return self.signal.loc[turbine].get(f"s1_over_s2_{year}", np.nan)


def _turbines(label: str, r: Results) -> str:
    """'T1 T2 T3 T4 T5 T6' -> 'all turbines', 'T3 T6' -> 'T3 and T6'."""
    ids = [int(x[1:]) for x in label.split()]
    return "all turbines" if ids == r.turbines else _names(ids)


def figures(r: Results) -> dict:
    f = {"baseline": r.baseline, "first_year": r.years[0], "last_year": r.years[-1], "pre_year": PRE_YEAR,
         "step_year": STEP_YEAR, "n_turbines": len(r.turbines), "threshold": UNDERPERFORMANCE_THRESHOLD,
         "pl_low": PARTIAL_LOAD_KW[0], "pl_high": PARTIAL_LOAD_KW[1], "sector_deg": SECTOR_DEG,
         "min_neighbours": MIN_NEIGHBOURS, "n_boot": YAW_BOOTSTRAP, "rated_mw": len(r.turbines) * RATED_KW / 1000,
         "signal_change": f"{SIGNAL_CHANGE.day} {SIGNAL_CHANGE:%B %Y}", "change_month": f"{SIGNAL_CHANGE:%B %Y}",
         "yaw_agree_deg": YAW_AGREE_DEG,
         "winter": "-".join(pd.Timestamp(2000, m, 1).strftime("%B") for m in (WINTER[0], WINTER[-1]))}
    cod, last = pd.Timestamp(r.run["cod"]), pd.Timestamp(r.run["last"])
    f["period_start"], f["period_end"] = f"{cod.day} {cod:%b %Y}", f"{last.day} {last:%b %Y}"
    states = r.run["states"]
    post = sum(v for k, v in states.items() if k != "pre_cod")
    f["records_m"] = post / 1e6
    for s in STATES[1:]:
        f[f"share_{s}"] = states.get(s, 0) / post

    # long-term trend
    tr = r.trend
    sig = tr[(tr["ci_low"] > 0) | (tr["ci_high"] < 0)]
    f["trend_max_abs"] = tr["slope_pct_per_year"].abs().max()
    f["trend_months"] = tr["months"].max()
    f["trend_lag1_max"] = tr["lag1_autocorr"].max()
    f["trend_headline"] = "No measurable degradation." if sig.empty else f"A trend on {_names(sig.index)}."
    f["trend_verdict"] = ("none differs from zero at 95 % confidence" if sig.empty else
                          f"only {_names(sig.index)} differ{'s' if len(sig) == 1 else ''} from zero at 95 % confidence")

    # the wind speed signal
    ratio = r.annual["index_curve_scada_ws"] / r.annual["index_curve"]
    gain = ratio.xs(STEP_YEAR, level="year") / ratio.xs(PRE_YEAR, level="year") - 1
    f["step_min"], f["step_max"], f["step_max_t"] = gain.min(), gain.max(), gain.idxmax()
    before, below = r.signal["scada_over_mean_before"], 1 - r.signal["scada_over_mean_after"]
    f["sig_before_min"], f["sig_before_max"] = before.min(), before.max()
    f["sig_after_min"], f["sig_after_max"], f["sig_after_max_t"] = below.min(), below.max(), below.idxmax()
    s12 = r.signal[f"s1_over_s2_{STEP_YEAR}"] - 1
    f["s12_t"] = s12[below.idxmax()]
    f["s12_other_min"], f["s12_other_max"] = s12.drop(below.idxmax()).min(), s12.drop(below.idxmax()).max()
    last = r.years[-1]
    a = r.annual.xs(last, level="year")
    diff = (a["index_curve"] - a["index_nb"]).abs()
    dis = diff[diff > DISAGREE].index
    if len(dis) == 0:
        f["disagree"] = f"no turbine disagrees by more than {DISAGREE * 100:.0f} points"
    else:
        parts = [f"T{t} (power curve {a.loc[t, 'index_curve']:.3f}, neighbours {a.loc[t, 'index_nb']:.3f}; "
                 f"sensor 1 / sensor 2 {r.s12(t, STEP_YEAR):.3f} in {STEP_YEAR}, {r.s12(t, last):.3f} in {last}; "
                 f"{_plural(r.alarms_between(t, f'{last}-01', f'{last}-12'), 'anemometer alarm')} in {last})"
                 for t in dis]
        f["disagree"] = (f"{_names(dis)} disagree by more than {DISAGREE * 100:.0f} points: " + " and ".join(parts)
                         + ". Their anemometers change that year, so the power curve index is the one to distrust")

    # farm-wide year effect and the choice of baseline
    ye = r.year_effect
    odd = ye["year_effect"].abs().idxmax()
    f["ye_odd_year"], f["ye_odd"] = odd, ye.loc[odd, "year_effect"]
    f["ye_odd_above"], f["ye_odd_months"] = int(ye.loc[odd, "months_above"]), int(ye.loc[odd, "months"])
    f["ye_other_max"] = ye["year_effect"].drop(odd).abs().max()
    later = 1 - r.baselines.loc[r.baselines.index > PRE_YEAR, f"baseline_{PRE_YEAR}"]
    f["pre_base_min"], f["pre_base_max"] = later.min(), later.max()

    # power curves vs the catalogue
    b = r.aep[r.aep["year"] == r.baseline].set_index("turbine")
    f["n_complete"], f["hours_min"], f["hours_max"] = int(b["complete"].sum()), b["hours"].min(), b["hours"].max()
    for v in (6, 7, 8):
        f[f"cat{v}"] = aep_rayleigh(MM92_CURVE.index, MM92_CURVE.values, float(v))
    a7 = b["aep_ratio_7ms"] - 1
    f["aep7_min"], f["aep7_min_t"], f["aep7_max"], f["aep7_max_t"] = a7.min(), a7.idxmin(), a7.max(), a7.idxmax()
    hubs = b.groupby("hub_height_m")["aep_ratio_7ms"].mean() - 1
    f["hub_low"], f["hub_high"] = hubs.index.min(), hubs.index.max()
    f["hub_low_t"] = _names(b.index[b["hub_height_m"] == hubs.index.min()])
    f["aep7_hub_low"], f["aep7_hub_high"] = hubs.iloc[0], hubs.iloc[-1]
    if a7.idxmin() == s12.idxmax():
        f["aep_low_reason"] = (f"T{a7.idxmin()}'s lower curve goes with its higher-reading sensor 1 (section 1), so it is "
                               "more likely anemometer calibration than turbine performance")
    else:
        f["aep_low_reason"] = f"T{a7.idxmin()} has the lowest curve; its sensors do not single it out"
    partial, rated = [], []
    pl_ws, rated_ws = np.arange(5.0, 10.0), np.array([11.0, 12.0])
    for _, c in r.ref.groupby("turbine"):
        partial += list(interpolate(c["ws"], c["power_kw"], pl_ws) - MM92_CURVE.reindex(pl_ws).to_numpy())
        rated += list(interpolate(c["ws"], c["power_kw"], rated_ws) - MM92_CURVE.reindex(rated_ws).to_numpy())
    f["pl_dev_min"], f["pl_dev_max"] = min(partial), max(partial)
    f["rated_dev_min"], f["rated_dev_max"] = min(rated), max(rated)
    below = list(b.index[b["aep_ratio_7ms"] < 1])
    f["pl_side"] = ("on balance (AEP) above it on every turbine" if not below else
                    f"on balance (AEP) above it on every turbine except {_names(below)}")
    f["rated_side"] = ("below it on every turbine" if max(rated) < 0 else
                       "above it on every turbine" if min(rated) > 0 else "on both sides of it")

    # seasonality of the monthly power curve index (farm median)
    m = r.monthly[r.monthly["n_curve"] >= 500]
    farm = m.groupby("month")["index_curve"].median()
    cal = pd.PeriodIndex(farm.index, freq="M").month
    summer, winter = farm[np.isin(cal, (6, 7, 8))], farm[np.isin(cal, WINTER)]
    f["summer_min"], f["summer_max"], f["winter_min"], f["winter_max"] = (summer.min(), summer.max(), winter.min(),
                                                                          winter.max())

    # noise and episodes
    nz = r.noise.drop(index="all")
    nz.index = nz.index.astype(int)
    farm_row = r.noise.loc["all"]
    f["sd_min"], f["sd_max"] = nz["sd"].min(), nz["sd"].max()
    gap = nz["winter_mean"] - nz["other_mean"]
    st = gap.abs().idxmax()
    f["season_t"], f["season_winter"], f["season_other"] = st, nz.loc[st, "winter_mean"], nz.loc[st, "other_mean"]
    f["season_gap_max"] = gap.abs().max()
    f["eps_total"], f["chance_total"], f["chance_p"] = int(farm_row["episodes"]), farm_row["chance_episodes"], \
        farm_row["p_value"]
    excess = farm_row["p_value"] < 0.05
    f["eps_headline"] = ("Underperformance episodes more frequent than noise." if excess else
                         "Underperformance episodes no more frequent than noise.")
    n_conf = int(r.episodes["confirmed_by_power_curve"].sum())
    f["eps_confirmed"] = ("none is confirmed by the turbine's own power curve" if n_conf == 0 else
                          f"{n_conf} {'is' if n_conf == 1 else 'are'} confirmed by the turbine's own power curve")

    # yaw
    pooled = r.yaw[r.yaw["year"] == "all"].set_index("turbine")
    width = pooled["p95"] - pooled["p05"]
    well, poor = pooled[width < YAW_WELL_DETERMINED_DEG], pooled[width >= YAW_WELL_DETERMINED_DEG]
    f["yaw_well"] = ", ".join(f"T{t} {fmt(o, 'deg1')}" for t, o in well["offset_deg"].items()) or "none"
    f["yaw_well_width"] = YAW_WELL_DETERMINED_DEG
    f["yaw_poor"] = _names(poor.index) if len(poor) else "no turbine"
    f["yaw_poor_min"], f["yaw_poor_max"] = poor["offset_deg"].min(), poor["offset_deg"].max()
    f["yaw_fit_loss_max"], f["yaw_cos2_loss_max"] = pooled["loss_pct"].max() / 100, pooled["cos2_loss_pct"].max() / 100
    y17 = r.yaw[r.yaw["year"] == "2017"].set_index("turbine")["misalignment_deg"]
    agree = [t for t, v in WAKE_AWARE_2017.items() if abs(y17[t] - v) <= YAW_AGREE_DEG]
    differ = [t for t in WAKE_AWARE_2017 if t not in agree]
    pair = lambda t: f"T{t} ({fmt(y17[t], 'deg1')} here, {fmt(WAKE_AWARE_2017[t], 'deg1')} there)"
    f["yaw_agree"] = " and ".join(pair(t) for t in agree) if agree else "no turbine"
    f["yaw_differ"] = " and ".join(pair(t) for t in differ) if differ else "none"

    # lost energy
    lost_cols = [f"lost_{n}_mwh" for n in LOSS_STATES.values()]
    by_t = r.losses.groupby(level="turbine").sum()
    by_t["lost"] = by_t[lost_cols].sum(axis=1)
    share_t = by_t["lost"] / (by_t["actual_mwh"] + by_t["lost"])
    top = share_t.sort_values(ascending=False).index[:2]
    f["worst_t1"], f["worst_t2"], f["worst_t1_share"], f["worst_t2_share"] = top[0], top[1], share_t[top[0]], \
        share_t[top[1]]
    tot = by_t.sum()
    f["actual_gwh"], f["lost_gwh"] = tot["actual_mwh"] / 1000, tot["lost"] / 1000
    f["lost_share"] = tot["lost"] / (tot["actual_mwh"] + tot["lost"])
    f["avail"] = tot["actual_mwh"] / (tot["actual_mwh"] + tot["lost"])
    f["avail_gaps"] = tot["actual_mwh"] / (tot["actual_mwh"] + tot["lost"] + tot["gb_lost_downtime_in_gaps_mwh"])
    f["downtime_share"] = tot["lost_downtime_mwh"] / tot["lost"]
    f["gap_hours"] = tot["missing_hours"]
    by_y = r.losses.groupby(level="year").sum()
    avail_y = by_y["actual_mwh"] / (by_y["actual_mwh"] + by_y[lost_cols].sum(axis=1))
    f["worst_year"], f["worst_year_avail"] = avail_y.idxmin(), avail_y.min()
    stops = r.stops[r.stops["start"].dt.year == avail_y.idxmin()]
    f["worst_year_stops"] = " and ".join(
        f"{_article(f'{s.days:.0f}')} {s.days:.0f}-day *{s.message}* ({s.iec_category}) on "
        f"{_turbines(s.turbines, r)} from {s.start.day} {s.start:%B}" for s in stops.itertuples()
    ) or "none of the longest stops of the period"
    f["gb_downtime_gwh"] = tot["gb_lost_downtime_mwh"] / 1000
    f["gb_gaps_gwh"] = tot["gb_lost_downtime_in_gaps_mwh"] / 1000
    f["gb_outside_gwh"] = f["gb_downtime_gwh"] - f["gb_gaps_gwh"]
    f["ours_stops_gwh"] = (tot["lost_downtime_mwh"] + tot["lost_grid_or_park_stop_mwh"]) / 1000
    d = f["ours_stops_gwh"] / f["gb_outside_gwh"] - 1
    f["gb_outside_diff"] = f"{abs(100 * d):.1f} % {'lower' if d < 0 else 'higher'}"
    g = r.stops.loc[r.stops["hours_without_scada"].idxmax()]
    f["gap_event_hours"], f["gap_event_turbines"] = g["hours_without_scada"], _turbines(g["turbines"], r)
    f["gap_event"] = (f"*{g['message']}* ({g['iec_category']}) stop from {g['start'].day} {g['start']:%B %Y} to "
                      f"{g['end'].day} {g['end']:%B %Y}")
    return f


def table_signal(r: Results) -> str:
    last = r.years[-1]
    t = r.turbines
    a = r.annual
    rows = [["SCADA wind speed / mean of anemometers, after the change"]
            + [f"{r.signal.loc[i, 'scada_over_mean_after']:.3f}" for i in t]]
    for y in (STEP_YEAR, last):
        rows.append([f"sensor 1 / sensor 2, {y}"] + [f"{r.s12(i, y):.3f}" for i in t])
    for y in (PRE_YEAR, last):
        rows.append([f"own power curve, raw SCADA wind speed, {y}"]
                    + [f"{a.loc[(i, y), 'index_curve_scada_ws']:.3f}" for i in t])
        rows.append([f"own power curve, consistent wind speed, {y}"] + [f"{a.loc[(i, y), 'index_curve']:.3f}" for i in t])
        rows.append([f"vs neighbours, {y}"] + [f"{a.loc[(i, y), 'index_nb']:.3f}" for i in t])
    ratio = a["index_curve_scada_ws"] / a["index_curve"]
    gain = ratio.xs(STEP_YEAR, level="year") / ratio.xs(PRE_YEAR, level="year") - 1
    rows.append([f"apparent gain from the signal change, {PRE_YEAR} to {STEP_YEAR}"] + [fmt(gain[i], "spct1") for i in t])
    return _md([f"Baseline {r.baseline}"] + [f"T{i}" for i in t], rows)


def table_year_effect(r: Results) -> str:
    rows = []
    for y, e in r.year_effect.iterrows():
        rows.append([y, fmt(e["year_effect"], "spct1"), f"{int(e['months_above'])} of {int(e['months'])}"]
                    + [f"{r.baselines.loc[y, f'baseline_{b}']:.3f}" for b in (PRE_YEAR, r.baseline)])
    return _md(["Year", "season-matched year effect", "months above the other years",
                f"yearly index, baseline {PRE_YEAR}", f"yearly index, baseline {r.baseline}"], rows)


def table_aep(r: Results) -> str:
    b = r.aep[r.aep["year"] == r.baseline].set_index("turbine")
    rows = [[f"{v} m/s"] + [f"{b.loc[t, f'aep_ratio_{v}ms']:.3f}" for t in r.turbines] for v in (6, 7, 8)]
    return _md(["Rayleigh mean wind speed"] + [f"T{t}" for t in r.turbines], rows)


def table_trend(r: Results) -> str:
    tr = r.trend
    rows = [["trend vs neighbours [% / year]"] + [f"{tr.loc[t, 'slope_pct_per_year']:+.2f}" for t in r.turbines],
            ["95 % interval, autocorrelation allowed for"]
            + [f"{tr.loc[t, 'ci_low']:+.2f} / {tr.loc[t, 'ci_high']:+.2f}" for t in r.turbines],
            ["95 % interval, independent months"]
            + [f"{tr.loc[t, 'ci_low_iid']:+.2f} / {tr.loc[t, 'ci_high_iid']:+.2f}" for t in r.turbines],
            ["lag-1 autocorrelation"] + [f"{tr.loc[t, 'lag1_autocorr']:.2f}" for t in r.turbines]]
    return _md([""] + [f"T{t}" for t in r.turbines], rows)


def table_noise(r: Results) -> str:
    nz = r.noise.drop(index="all")
    nz.index = nz.index.astype(int)
    farm = r.noise.loc["all"]
    rows = [["standard deviation of the monthly index"] + [fmt(nz.loc[t, "sd"], "pct1") for t in r.turbines],
            ["lag-1 autocorrelation"] + [f"{nz.loc[t, 'lag1_autocorr']:.2f}" for t in r.turbines],
            ["mean in winter (Dec-Feb)"] + [f"{nz.loc[t, 'winter_mean']:.3f}" for t in r.turbines],
            ["mean in the other months"] + [f"{nz.loc[t, 'other_mean']:.3f}" for t in r.turbines],
            [f"months below {UNDERPERFORMANCE_THRESHOLD}"] + [fmt(nz.loc[t, "share_below"], "pct0") for t in r.turbines],
            ["episodes found"] + [f"{int(nz.loc[t, 'episodes'])}" for t in r.turbines],
            ["episodes expected from noise alone"] + [f"{nz.loc[t, 'chance_episodes']:.1f}" for t in r.turbines]]
    table = _md([""] + [f"T{t}" for t in r.turbines], rows)
    return table + (f"\n\nFarm: {int(farm['episodes'])} episodes found, {farm['chance_episodes']:.1f} expected from "
                    f"noise alone, p = {farm['p_value']:.2f} for at least as many.")


def table_episodes(r: Results) -> str:
    nz = r.noise.drop(index="all")
    nz.index = nz.index.astype(int)
    def weak_season(turbine: int, winter_months: int, months: int) -> bool:
        winter_low = nz.loc[turbine, "winter_mean"] < nz.loc[turbine, "other_mean"]
        return winter_months == months if winter_low else winter_months == 0

    rows = []
    for e in r.episodes.itertuples():
        alarms = r.alarms_between(e.turbine, e.start, e.end)
        year = int(e.start[:4])
        drift = abs(r.s12(e.turbine, year) - r.s12(e.turbine, STEP_YEAR))
        if e.confirmed_by_power_curve:
            reading = "confirmed: less power from the same measured wind"
        elif alarms >= ALARMS_INCONCLUSIVE:
            reading = f"not conclusive: {alarms} anemometer alarms in these months, so the power curve check is unreliable"
        elif drift > 0.01:
            reading = (f"not conclusive: the turbine's sensor ratio moves that year ({r.s12(e.turbine, STEP_YEAR):.3f} in "
                       f"{STEP_YEAR}, {r.s12(e.turbine, year):.3f} in {year}), so the power curve check is unreliable")
        elif weak_season(e.turbine, e.winter_months, e.months):
            reading = ("not confirmed; it falls in the season in which this turbine's index is always lower "
                       "(winter / other-month means above)")
        else:
            reading = "not confirmed: less wind than its neighbours rather than less power from the same wind"
        rows.append([f"T{e.turbine}", _month_span(e.start, e.end), f"{e.mean_index_nb:.3f}",
                     f"{e.mean_index_curve_rel:.3f}", reading])
    return _md(["Turbine", "Months", "Index vs neighbours", "Power curve index vs farm", "Reading"], rows)


def table_yaw(r: Results) -> str:
    p = r.yaw[r.yaw["year"] == "all"].set_index("turbine")
    t = r.turbines
    rows = [["vane offset, all years [°]"] + [f"{p.loc[i, 'offset_deg']:+.1f}" for i in t],
            ["5-95 % bootstrap over years and days [°]"] + [f"{p.loc[i, 'p05']:+.1f} / {p.loc[i, 'p95']:+.1f}" for i in t],
            ["range of the single-year estimates [°]"]
            + [f"{p.loc[i, 'years_min']:+.1f} / {p.loc[i, 'years_max']:+.1f}" for i in t],
            ["median vane reading [°]"] + [f"{p.loc[i, 'median_vane']:+.1f}" for i in t],
            ["misalignment where it runs (offset - median vane) [°]"] + [f"{p.loc[i, 'misalignment_deg']:+.1f}" for i in t],
            ["energy cost, fitted curve [%]"] + [f"{p.loc[i, 'loss_pct']:.2f}" for i in t],
            ["energy cost, cos² of the misalignment [%]"] + [f"{p.loc[i, 'cos2_loss_pct']:.2f}" for i in t]]
    return _md([""] + [f"T{i}" for i in t], rows)


def table_losses(r: Results) -> str:
    lost_cols = [f"lost_{n}_mwh" for n in LOSS_STATES.values()]
    y = r.losses.groupby(level="year").sum()
    cod = pd.Timestamp(r.run["cod"])
    rows = []
    for year, v in y.iterrows():
        start = max(pd.Timestamp(f"{year}-01-01"), cod.tz_localize(None))
        hours = (pd.Timestamp(f"{year + 1}-01-01") - start).total_seconds() / 3600
        lost = v[lost_cols].sum()
        label = f"{year} (from {start.day} {start:%b})" if start.month != 1 or start.day != 1 else str(year)
        rows.append([label, fmt(v["actual_mwh"], "int"), fmt(lost, "int"), fmt(v["lost_downtime_mwh"], "int"),
                     fmt(v["actual_mwh"] / (v["actual_mwh"] + lost), "pct1"),
                     fmt(v["actual_mwh"] / (v["actual_mwh"] + lost + v["gb_lost_downtime_in_gaps_mwh"]), "pct1"),
                     fmt(v["actual_mwh"] / (len(r.turbines) * RATED_KW / 1000 * hours), "pct1"),
                     fmt(v["missing_hours"], "int")])
    return _md(["Year", "Production [MWh]", "Lost [MWh]", "of which downtime", "Energy availability",
                "with SCADA gaps", "Capacity factor", "Turbine-hours without data"], rows)


def table_stops(r: Results) -> str:
    rows = [[_turbines(s.turbines, r), f"{s.start:%Y-%m-%d}", f"{s.days:.1f}", f"{s.message} ({s.iec_category})",
             fmt(s.hours_without_scada, "int")] for s in r.stops.itertuples()]
    return _md(["Turbines", "Start", "Days", "Message (IEC category)", "Turbine-hours without SCADA data"], rows)


TABLES = {"signal": table_signal, "year_effect": table_year_effect, "aep": table_aep, "trend": table_trend,
          "noise": table_noise, "episodes": table_episodes, "yaw": table_yaw, "losses": table_losses,
          "stops": table_stops}


def render(results_dir: Path, template: Path) -> str:
    r = Results(results_dir)
    f = figures(r)

    def sub(m: re.Match) -> str:
        name, kind = m.group(1), m.group(2)
        if name.startswith("table:"):
            return TABLES[name.removeprefix("table:")](r)
        return fmt(f[name], kind)

    return PLACEHOLDER.sub(sub, template.read_text(encoding="utf-8"))


def write(results_dir: Path, readme: Path, template: Path = Path("README.template.md")) -> None:
    readme.write_text(render(results_dir, template), encoding="utf-8")
