# Wind turbine power curves and underperformance on open SCADA data

![tests](https://github.com/kwwaleszczynski-del/wind-power-curve-kelmarsh/actions/workflows/ci.yml/badge.svg)

Performance analysis of the **Kelmarsh wind farm** (UK, {{n_turbines}} x Senvion MM92, {{rated_mw|f1}} MW) from its
open 10-minute SCADA data, {{first_year}}-{{last_year}}: data cleaning with the turbines' own event logs, **power
curves with IEC 61400-12-1 binning on nacelle anemometry** (air density normalisation, method of bins, AEP; not a
conforming power performance test, which needs a met mast or a nacelle transfer function), comparison of the
turbines with each other and with the manufacturer's catalogue curve, **underperformance tracking** against two
independent references, **static yaw misalignment** from the nacelle vane, and an estimate of the **energy lost**
to downtime, grid stops and curtailment.

Every result figure below is written by `python -m wind_power_curve readme` from the tables in `results/`.

## Key results ({{period_start}} - {{period_end}}, {{records_m|f1}} million 10-minute records)

- **{{share_normal|pct1}}** of the records after commercial operation are normal operation; the rest are stops
  ({{share_stop|pct1}}), missing data ({{share_missing|pct1}}), grid / park controller stops
  ({{share_stop_grid|pct1}}), anemometer faults ({{share_sensor|pct1}}), curtailment ({{share_curtailed|pct2}}) and
  icing ({{share_icing|pct2}}).
- **{{trend_headline}}** Relative to its neighbours, every turbine's long-term trend lies within
  ±{{trend_max_abs|f1}} % per year, and {{trend_verdict}} ({{trend_months}} months, intervals widened for the
  autocorrelation of the monthly index).
- **A data trap, caught.** In the week of {{signal_change}} the SCADA wind speed silently changed definition.
  Used as is, it makes the turbines' power curves look {{step_min|pct1}} to {{step_max|pct1}} better in
  {{step_year}} than in {{pre_year}} (T{{step_max_t}} most).
  Rebuilt from the two anemometers, the jump disappears, and production relative to the neighbouring turbines
  shows no step at that date.
- **The baseline year matters.** Matched month by month, the farm's power curve index of every year lies within
  {{ye_other_max|pct1}} of the others except {{ye_odd_year}}, which sits {{ye_odd|spct1}} apart
  ({{ye_odd_above}} of {{ye_odd_months}} months above the other years). The analysis uses {{baseline}} as the
  baseline; what makes {{ye_odd_year}} different (weather, or something all nacelle anemometers share) needs an
  independent wind measurement to settle.
- **Power curves** measured on the nacelle anemometers give {{aep7_min|spct1}} (T{{aep7_min_t}}) to
  {{aep7_max|spct1}} (T{{aep7_max_t}}) AEP against the MM92 catalogue curve at 7 m/s, the usual optimism of
  nacelle anemometry rather than better turbines.
- **{{eps_headline}}** {{eps_total}} episodes of two or more months below {{threshold|f2}} times the neighbours'
  production were flagged; noise with each turbine's own spread and autocorrelation gives {{chance_total|f1}} on
  average (p = {{chance_p|f2}}), and {{eps_confirmed}}.
- **Static yaw misalignment** is small where it is well determined: vane offsets {{yaw_well}}; {{yaw_poor}} point
  to {{yaw_poor_max|deg1}} to {{yaw_poor_min|deg1}} with wide intervals. The energy cost is indicative only: at
  most {{yaw_fit_loss_max|pct2}} of partial-load energy from the fitted curve, at most {{yaw_cos2_loss_max|pct1}}
  for a pure cos² law (section 5).
- **Lost energy: {{lost_gwh|f1}} GWh, {{lost_share|pct1}} of potential production** (energy-based availability
  {{avail|pct1}}, or {{avail_gaps|pct1}} once the {{gap_hours|int}} turbine-hours of SCADA gaps are priced with the
  operator's own loss estimate), {{downtime_share|pct0}} of it downtime. T{{worst_t1}} and T{{worst_t2}} lose most
  ({{worst_t1_share|pct1}} and {{worst_t2_share|pct1}}); the worst year is {{worst_year}} (availability
  {{worst_year_avail|pct1}}).

### 1. The wind speed signal changes in {{change_month}}

Until early April the SCADA `Wind speed` equals the mean of the two nacelle anemometers (median ratio
{{sig_before_min|f3}}-{{sig_before_max|f3}} per turbine from mid-{{pre_year}}, when the two sensors appear in the
export). From the week of {{signal_change}}, on all turbines at once, it follows the lower-reading sensor 2 and sits
{{sig_after_min|pct1}}-{{sig_after_max|pct1}} below that mean (median per turbine), most on T{{sig_after_max_t}},
whose sensor 1 reads {{s12_t|pct1}} above sensor 2 in {{step_year}} ({{s12_other_min|pct1}}-{{s12_other_max|pct1}}
on the other turbines).

![wind speed signal](docs/img/wind_speed_signal.png)

With the turbine's own power curve as the reference, that looks like a step in performance at the date of the
change; the anemometer-independent comparison with the neighbours shows nothing of the kind:

{{table:signal}}

The step is permanent in the raw index. With a baseline after the change, as here, it shows as the years before
the change looking worse ({{pre_year}} rows); with a baseline before it, as the years after looking better.

In {{last_year}}, {{disagree}}.

**The baseline year.** A yearly power curve index depends on the year chosen as the baseline and on the mix of
seasons in the year (a partial first year has more summer). Compared month by month with the same calendar month
of the other years, the farm's power curve index is flat except for one year:

{{table:year_effect}}

All turbines move together, so this is not a turbine problem; it can come from the weather of that year
(stability, turbulence) or from something all nacelle anemometers share. Telling these apart needs an
independent wind measurement (met mast, lidar or a reanalysis such as ERA5), which this project does not use.
With {{pre_year}} as the baseline, every later year looked {{pre_base_min|pct1}} to {{pre_base_max|pct1}} worse, a drop that
was in fact {{pre_year}} being the odd year; the baseline is therefore {{baseline}}, a year with both anemometers in the
export.

### 2. Data cleaning

![cleaning example](docs/img/cleaning_example.png)

Stops sit on the zero line; the green points above the curve are records where the two anemometers disagree, so
the wind speed is too low for the power produced.

### 3. Power curves vs the catalogue curve

![power curves](docs/img/power_curves.png)

Baseline year {{baseline}}, {{n_complete}} of {{n_turbines}} databases complete by the IEC criteria
({{hours_min|int}}-{{hours_max|int}} hours of normal operation each). AEP relative to the same AEP from the MM92
catalogue curve ({{cat6|int}} / {{cat7|int}} / {{cat8|int}} MWh per year):

{{table:aep}}

In partial load (5-9 m/s) the measured curves lie {{pl_dev_min|sint}} to {{pl_dev_max|sint}} kW from the catalogue,
{{pl_side}}: a nacelle anemometer behind the rotor reads below the free-stream wind. At 11-12 m/s, just below
rated power, they lie {{rated_dev_min|sint}} to {{rated_dev_max|sint}} kW from it, {{rated_side}}.
{{aep_low_reason}}; settling that needs a met mast or a lidar. The turbines on {{hub_low|f1}} m towers ({{hub_low_t}}) average
{{aep7_hub_low|spct1}} at 7 m/s, the ones on {{hub_high|f1}} m {{aep7_hub_high|spct1}}. Per-year curves are in
`results/power_curves_by_year.csv` and per-year AEP ratios in `results/aep_vs_catalogue.csv`.

### 4. Underperformance over time

![performance index](docs/img/performance_index.png)

The monthly power curve index (farm median) swings with the season, {{summer_min|f2}}-{{summer_max|f2}} in summer
and {{winter_min|f2}}-{{winter_max|f2}} in winter (the chart shows its 12-month mean), so on its own it cannot
detect changes of a few percent. The neighbour index (blue) has no such farm-wide cycle, but it is not free of the
season either: the sector ratios that define it are a yearly average, while shear and stability, which favour some
positions and hub heights, change with the season. T{{season_t}} averages {{season_winter|f3}} in winter and
{{season_other|f3}} in the other months.

{{table:trend}}

Months with the neighbour index below {{threshold|f2}} are flagged; two or more consecutive flagged months form an
episode. How often noise alone does that depends on the spread and the autocorrelation of each turbine's monthly
index, so the count is compared with simulated AR(1) series that have the turbine's own mean, standard deviation
and lag-1 autocorrelation and no fault:

{{table:noise}}

Each episode is then cross-checked with the turbine's power curve index relative to the farm in the same months:

{{table:episodes}}

### 5. Static yaw misalignment

![yaw misalignment](docs/img/yaw_misalignment.png)

{{table:yaw}}

The vane offset is the vane reading at which the turbine produces most, the setting one would correct. The
turbine does not run at a vane reading of exactly 0 but around its median, so its misalignment from the
orientation of maximum power is the offset minus that median. The interval resamples whole years first and then
days within them, so it carries the year-to-year variation; a lopsided interval or a wide range of single-year
estimates means the power ratio is nearly flat over the observed vane range and the peak is poorly located. These
turbines are worth a check with a better reference (spinner anemometer or lidar) before anyone corrects a vane
offset.

The energy cost is indicative. The fitted curve gives the cost at a vane reading of 0, but noise in the vane
reading flattens the fitted curve, which understates it; a pure cos² law at the misalignment gives the other row.
Neither is a measurement of lost energy.

**Not the same numbers as in wind-wake-aware-verification.** Its
[static yaw misalignment](https://github.com/kwwaleszczynski-del/wind-wake-aware-verification#static-yaw-misalignment)
fits the same cos² curve against the nacelle position relative to the neighbours' nacelles instead of the
turbine's own vane, with an expected power that includes the wakes, per year. The sign convention is the same
(the vane reads wind direction minus nacelle position), so per year `misalignment_deg` in
`results/yaw_misalignment.csv` is directly comparable. For 2017 the two methods agree within
{{yaw_agree_deg|f1}}° on {{yaw_agree}}, and disagree on {{yaw_differ}}. Neither is an absolute measurement; a
misalignment only one of them finds needs that check with a better reference too.

### 6. Lost energy

![lost energy](docs/img/lost_energy.png)

{{table:losses}}

"With SCADA gaps" adds the operator's (Greenbyte) downtime loss inside the gaps, which this analysis does not
price. In {{worst_year}} the longest stops are {{worst_year_stops}}. The longest stops of the whole period:

{{table:stops}}

The operator's own system (Greenbyte) attributes {{gb_downtime_gwh|f1}} GWh to downtime over the same period.
{{gb_gaps_gwh|f1}} GWh of that falls into the {{gap_hours|int}} turbine-hours of SCADA gaps without any wind data,
which this analysis leaves unallocated instead of guessing. The largest gap, {{gap_event_hours|int}} turbine-hours
on {{gap_event_turbines}}, is the {{gap_event}}: a grid event, which with SCADA data would have counted as a grid
stop. Outside the gaps the estimate here is {{gb_outside_diff}} (Greenbyte {{gb_outside_gwh|f1}} GWh,
here {{ours_stops_gwh|f1}} GWh of downtime plus grid / park stops).

The same farm's lost energy appears with other scopes in two later projects, each compared with Greenbyte on its
own scope (figures from those repositories): [wind-om-reliability](https://github.com/kwwaleszczynski-del/wind-om-reliability)
prices every stop interval of the *status log* 2016-2021 (3.43 GWh, 5 % above Greenbyte where SCADA rows exist),
and [wind-downtime-availability](https://github.com/kwwaleszczynski-del/wind-downtime-availability) only the logged
stops of its test years 2020-2021 (1.85-1.96 GWh depending on the wind reference, Greenbyte 2.0 GWh). None of the
three prices the SCADA gaps.

## Method

### Data and cleaning

Each 10-minute record gets exactly one state; only `normal` records are used for power curves and performance
indices.

| State | Rule |
|---|---|
| `pre_cod` | before the commercial operation date ({{period_start}}) |
| `missing` | no wind speed or no power |
| `sensor` | anemometer fault: out of range, frozen for 30 min, or the two anemometers disagree by > max(1 m/s, 15 %) |
| `stop_grid` | a `Stop` event in the status log with IEC category *Out of Electrical Specification* or *Requested Shutdown* (grid loss, park controller) |
| `stop` | any other `Stop` event, or power <= 0 at >= 4.5 m/s without an event |
| `curtailed` | a power-reduction event in the log, or blades pitched > 4 deg above the turbine's median pitch for that wind speed while power is < 85 % of the median |
| `icing` | nacelle temperature <= 2 degC and power < 70 % of the turbine's warm-weather median curve |
| `normal` | everything else |

Status events are matched to 10-minute intervals by overlap (an event from 10:05 to 10:12 marks the 10:00
interval). For the reference curves only, points further than 4 robust standard deviations (MAD) from their bin
median are also dropped; performance tracking keeps them, otherwise it would filter out the underperformance it
is looking for.

**A consistent wind speed.** The SCADA `Wind speed` signal is the mean of the two nacelle anemometers until
{{signal_change}} and follows only the lower-reading sensor 2 afterwards (section 1). The analysis therefore
rebuilds the mean of sensors 1 and 2 wherever both report, and uses the SCADA signal only where they do not. The
individual sensors are exported from mid-{{pre_year}} only; before that the SCADA signal is assumed to be the same
mean, as it verifiably is from then until the change.

### Power curves (IEC 61400-12-1 method of bins)

- Air density from the nacelle temperature and the ISO standard atmosphere pressure at hub height (site
  elevation + hub height; no pressure or humidity signal is available).
- Wind speed normalised to 1.225 kg/m³ with `V_n = V (rho / 1.225)^(1/3)` (active power control).
- 0.5 m/s bins centred on multiples of 0.5 m/s, mean wind speed and mean power per bin, bins with fewer than
  three records (30 min) dropped, type A uncertainty `std / sqrt(n)` per bin, IEC database completeness check.
- AEP for Rayleigh wind speed distributions (mean 6, 7, 8 m/s), curve extended at its last value to cut-out
  (IEC "AEP-extrapolated"), compared with the same AEP from the MM92 catalogue curve.

Density, normalisation, binning, the completeness check and the AEP are computed by
[res-asset-kpi](https://github.com/kwwaleszczynski-del/res-asset-kpi) (`res_asset_kpi.wind`), the KPI library
extracted from this and five related projects.

### Underperformance: two references

| | own power curve (`index_curve`) | neighbours (`index_nb`) |
|---|---|---|
| expected power | turbine's binned curve from the baseline year ({{baseline}}) at its normalised nacelle wind speed | median power of the other turbines running normally at the same time (at least {{min_neighbours}}) x a ratio learned per {{sector_deg|f0}} deg wind direction sector in the baseline year |
| strength | absolute: also sees problems shared by the whole farm | independent of the turbine's anemometer; no farm-wide seasonal cycle |
| weakness | moves with anemometer and signal changes and with the season (stability, turbulence) | blind to problems that hit all turbines at once; a turbine-specific seasonal pattern remains (shear, stability) |

Both are computed as actual / expected energy in normal operation and partial load ({{pl_low|f0}}-{{pl_high|f0}}
kW), per month and per year. A month is flagged when `index_nb < {{threshold|f2}}`; two or more consecutive flagged
months form an **episode**. The number of episodes noise alone produces is estimated per turbine from 5,000
simulated AR(1) series with the turbine's own mean, standard deviation and lag-1 autocorrelation. Each episode is
cross-checked with the power curve index of the same months *relative to the farm median*: if that is also low the
turbine converted less wind into power (a performance problem); if it is normal the turbine received less wind
than its neighbours (a flow, wake or shear effect), unless the turbine's anemometers change in those months, which
makes the check unreliable. Long-term drift is the Theil-Sen slope of the monthly `index_nb`; its 95 % interval
is widened by sqrt((1 + r) / (1 - r)) for the lag-1 autocorrelation r of the detrended series (at most
{{trend_lag1_max|f2}}), which scipy's interval assumes to be zero.

### Static yaw misalignment

In partial load (5-10 m/s) the power ratio `P / expected_from_neighbours` is fitted against the nacelle vane
angle with `r = A + R cos(2 (vane - theta))`, which is linear in its coefficients and exact for the usual
cos² dependence of power on the inflow angle. The peak `theta` is the vane reading at which the turbine produces
most, i.e. the static offset of the vane. Uncertainty: 5-95 % of {{n_boot}} bootstrap resamples, of days for a
single year and of years and then days for the estimate over all years. Normalising by the turbine's own
anemometer instead gives a large spurious offset (+6 to +14 deg on every turbine in 2017), because the nacelle
anemometer reading itself depends on the inflow angle.

### Lost energy

Expected power during stops, curtailment and icing is the turbine's reference curve evaluated at a wind speed
estimated from its neighbours (median of their normalised wind speeds x a per-sector speed-up factor learned in
the baseline year); if fewer than {{min_neighbours}} neighbours run normally, the turbine's own anemometer is
used. Lost energy is the positive shortfall `expected - actual`. Records without any wind or power data get no
estimate and are reported as missing hours; actual production during such SCADA gaps is taken from the 10-minute
energy counter, which often keeps running.

## Limitations

- **Nacelle anemometry, not a met mast.** The binning and normalisation follow IEC 61400-12-1, but wind speed
  comes from the nacelle anemometers behind the rotor without a nacelle transfer function (IEC 61400-12-2), so
  the absolute curves are biased (typically optimistic in partial load). Comparisons between turbines and over
  time are the robust use.
- **No independent wind reference.** The farm-wide offset of {{ye_odd_year}} and any effect shared by all
  turbines (weather, all anemometers) cannot be attributed without one.
- **The catalogue curve is not a warranty.** The MM92 curve (Open Energy Platform turbine library via
  windpowerlib, originally windenergie-im-binnenland.de) is the published sales curve at 1.225 kg/m³; the
  contractual power curve and its tolerances are not public.
- **Relative references.** `index_nb` cannot see problems that affect every turbine at once and keeps a
  turbine-specific seasonal pattern; both indices are relative to the {{baseline}} baseline, so a turbine that was
  already underperforming then looks normal.
- **Simple noise model.** The chance number of episodes assumes Gaussian AR(1) months; the trend interval uses an
  effective sample size rather than a full time-series model.
- **Simple density model.** Standard-atmosphere pressure, no humidity correction, nacelle temperature as the
  ambient temperature.
- **Heuristic cleaning.** The thresholds above are judgement calls; status logs are incomplete for short events.
  Icing is rare at this lowland UK site and the icing rule has little to work with.
- **No uncertainty propagation** beyond the per-bin type A uncertainty, the trend interval and the bootstrap of
  the yaw estimate; the yaw energy cost is indicative.

## Run it

```bash
pip install -e ".[dev]"
pytest -q
python -m wind_power_curve fetch --years 2016 2017 2018 2019 2020 2021   # ~1.8 GB from Zenodo, once
python -m wind_power_curve run   --years 2016 2017 2018 2019 2020 2021 --baseline-year {{baseline}} --readme README.md
```

`fetch` downloads the yearly archives into `data/raw` and checks their MD5 checksums; `run` caches each year as
Parquet in `data/processed`, writes tables to `results/` and charts to `docs/img/`, and with `--readme` renders
this README from `README.template.md` and the new tables (`python -m wind_power_curve readme` does only that). A
full run over six years (1.9 million records) takes a few minutes on a laptop.

```
src/wind_power_curve/
  zenodo.py       download from Zenodo with checksum verification
  scada.py        Greenbyte CSV parser (10-minute data + status logs), Parquet cache, turbine metadata
  cleaning.py     consistent wind speed, record classification (stops, curtailment, icing, sensor faults)
  power_curve.py  MM92 catalogue curve; density, binning and AEP from res-asset-kpi
  performance.py  reference curves, neighbour models, performance indices, noise, episodes, yaw, lost energy
  pipeline.py     glue: raw records -> analysis-ready frame, longest stops
  plots.py        charts
  readme.py       README.md from README.template.md and results/
  cli.py          command line interface
tests/            unit tests on synthetic data and fake downloads (no network)
```

## Data and license

Code: MIT. Data: *Kelmarsh wind farm data*, C. Plumley and R. Takeuchi, Cubico Sustainable Investments,
[doi:10.5281/zenodo.16807551](https://doi.org/10.5281/zenodo.16807551), licensed CC-BY-4.0. The data are
downloaded on demand and are not part of this repository; `results/` contains derived tables only.
