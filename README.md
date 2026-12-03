# Wind turbine power curves and underperformance on open SCADA data

![tests](https://github.com/kwwaleszczynski-del/wind-power-curve-kelmarsh/actions/workflows/ci.yml/badge.svg)

Performance analysis of the **Kelmarsh wind farm** (UK, 6 x Senvion MM92, 12.3 MW) from its
open 10-minute SCADA data, 2016-2021: data cleaning with the turbines' own event logs, **power
curves with IEC 61400-12-1 binning on nacelle anemometry** (air density normalisation, method of bins, AEP; not a
conforming power performance test, which needs a met mast or a nacelle transfer function), comparison of the
turbines with each other and with the manufacturer's catalogue curve, **underperformance tracking** against two
independent references, **static yaw misalignment** from the nacelle vane, and an estimate of the **energy lost**
to downtime, grid stops and curtailment.

Every result figure below is written by `python -m wind_power_curve readme` from the tables in `results/`.

## Key results (15 Apr 2016 - 31 Dec 2021, 1.8 million 10-minute records)

- **96.4 %** of the records after commercial operation are normal operation; the rest are stops
  (1.6 %), missing data (1.5 %), grid / park controller stops
  (0.1 %), anemometer faults (0.2 %), curtailment (0.05 %) and
  icing (0.01 %).
- **No measurable degradation.** Relative to its neighbours, every turbine's long-term trend lies within
  ±0.3 % per year, and none differs from zero at 95 % confidence (69 months, intervals widened for the
  autocorrelation of the monthly index).
- **A data trap, caught.** In the week of 9 April 2018 the SCADA wind speed silently changed definition.
  Used as is, it makes the turbines' power curves look 2.9 % to 10.8 % better in
  2019 than in 2017 (T1 most).
  Rebuilt from the two anemometers, the jump disappears, and production relative to the neighbouring turbines
  shows no step at that date.
- **The baseline year matters.** Matched month by month, the farm's power curve index of every year lies within
  0.3 % of the others except 2017, which sits +1.0 % apart
  (9 of 12 months above the other years). The analysis uses 2019 as the
  baseline; what makes 2017 different (weather, or something all nacelle anemometers share) needs an
  independent wind measurement to settle.
- **Power curves** measured on the nacelle anemometers give -1.1 % (T1) to
  +3.0 % (T5) AEP against the MM92 catalogue curve at 7 m/s, the usual optimism of
  nacelle anemometry rather than better turbines.
- **Underperformance episodes no more frequent than noise.** 7 episodes of two or more months below 0.97 times the neighbours'
  production were flagged; noise with each turbine's own spread and autocorrelation gives 6.8 on
  average (p = 0.52), and none is confirmed by the turbine's own power curve.
- **Static yaw misalignment** is small where it is well determined: vane offsets T3 +1.2°, T5 -2.2°, T6 +0.5°; T1, T2 and T4 point
  to -5.3° to -7.1° with wide intervals. The energy cost is indicative only: at
  most 0.43 % of partial-load energy from the fitted curve, at most 1.3 %
  for a pure cos² law (section 5).
- **Lost energy: 3.1 GWh, 1.7 % of potential production** (energy-based availability
  98.3 %, or 97.0 % once the 4,641 turbine-hours of SCADA gaps are priced with the
  operator's own loss estimate), 93 % of it downtime. T6 and T5 lose most
  (3.0 % and 2.6 %); the worst year is 2021 (availability
  95.8 %).

### 1. The wind speed signal changes in April 2018

Until early April the SCADA `Wind speed` equals the mean of the two nacelle anemometers (median ratio
0.996-1.000 per turbine from mid-2017, when the two sensors appear in the
export). From the week of 9 April 2018, on all turbines at once, it follows the lower-reading sensor 2 and sits
1.1 %-3.7 % below that mean (median per turbine), most on T1,
whose sensor 1 reads 7.3 % above sensor 2 in 2019 (1.9 %-4.2 %
on the other turbines).

![wind speed signal](docs/img/wind_speed_signal.png)

With the turbine's own power curve as the reference, that looks like a step in performance at the date of the
change; the anemometer-independent comparison with the neighbours shows nothing of the kind:

| Baseline 2019 | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| SCADA wind speed / mean of anemometers, after the change | 0.963 | 0.983 | 0.982 | 0.989 | 0.985 | 0.979 |
| sensor 1 / sensor 2, 2019 | 1.073 | 1.028 | 1.037 | 1.019 | 1.030 | 1.042 |
| sensor 1 / sensor 2, 2021 | 1.083 | 1.046 | 1.037 | 1.024 | 1.031 | 1.044 |
| own power curve, raw SCADA wind speed, 2017 | 0.912 | 0.963 | 0.953 | 0.986 | 0.970 | 0.945 |
| own power curve, consistent wind speed, 2017 | 1.010 | 1.004 | 1.004 | 1.015 | 1.013 | 1.005 |
| vs neighbours, 2017 | 0.994 | 0.990 | 1.006 | 0.998 | 1.002 | 1.014 |
| own power curve, raw SCADA wind speed, 2021 | 1.036 | 1.052 | 0.993 | 0.983 | 0.994 | 0.988 |
| own power curve, consistent wind speed, 2021 | 1.020 | 1.027 | 0.995 | 0.977 | 0.996 | 0.993 |
| vs neighbours, 2021 | 0.982 | 0.985 | 0.994 | 0.993 | 1.006 | 1.004 |
| apparent gain from the signal change, 2017 to 2019 | +10.8 % | +4.3 % | +5.4 % | +2.9 % | +4.3 % | +6.3 % |

The step is permanent in the raw index. With a baseline after the change, as here, it shows as the years before
the change looking worse (2017 rows); with a baseline before it, as the years after looking better.

In 2021, T1 and T2 disagree by more than 2 points: T1 (power curve 1.020, neighbours 0.982; sensor 1 / sensor 2 1.073 in 2019, 1.083 in 2021; 51 anemometer alarms in 2021) and T2 (power curve 1.027, neighbours 0.985; sensor 1 / sensor 2 1.028 in 2019, 1.046 in 2021; 1 anemometer alarm in 2021). Their anemometers change that year, so the power curve index is the one to distrust.

**The baseline year.** A yearly power curve index depends on the year chosen as the baseline and on the mix of
seasons in the year (a partial first year has more summer). Compared month by month with the same calendar month
of the other years, the farm's power curve index is flat except for one year:

| Year | season-matched year effect | months above the other years | yearly index, baseline 2017 | yearly index, baseline 2019 |
|---|---|---|---|---|
| 2016 | -0.2 % | 3 of 9 | 0.978 | 0.988 |
| 2017 | +1.0 % | 9 of 12 | 0.998 | 1.008 |
| 2018 | -0.3 % | 5 of 12 | 0.988 | 1.000 |
| 2019 | +0.1 % | 7 of 12 | 0.988 | 0.997 |
| 2020 | -0.1 % | 5 of 12 | 0.990 | 0.997 |
| 2021 | 0.0 % | 6 of 12 | 0.987 | 0.996 |

All turbines move together, so this is not a turbine problem; it can come from the weather of that year
(stability, turbulence) or from something all nacelle anemometers share. Telling these apart needs an
independent wind measurement (met mast, lidar or a reanalysis such as ERA5), which this project does not use.
With 2017 as the baseline, every later year looked 1.0 % to 1.3 % worse, a drop that
was in fact 2017 being the odd year; the baseline is therefore 2019, a year with both anemometers in the
export.

### 2. Data cleaning

![cleaning example](docs/img/cleaning_example.png)

Stops sit on the zero line; the green points above the curve are records where the two anemometers disagree, so
the wind speed is too low for the power produced.

### 3. Power curves vs the catalogue curve

![power curves](docs/img/power_curves.png)

Baseline year 2019, 6 of 6 databases complete by the IEC criteria
(8,563-8,642 hours of normal operation each). AEP relative to the same AEP from the MM92
catalogue curve (5,281 / 7,030 / 8,581 MWh per year):

| Rayleigh mean wind speed | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| 6 m/s | 0.990 | 1.038 | 1.026 | 1.022 | 1.043 | 1.023 |
| 7 m/s | 0.989 | 1.028 | 1.018 | 1.015 | 1.030 | 1.016 |
| 8 m/s | 0.989 | 1.021 | 1.013 | 1.010 | 1.022 | 1.010 |

In partial load (5-9 m/s) the measured curves lie -12 to +83 kW from the catalogue,
on balance (AEP) above it on every turbine except T1: a nacelle anemometer behind the rotor reads below the free-stream wind. At 11-12 m/s, just below
rated power, they lie -68 to -14 kW from it, below it on every turbine.
T1's lower curve goes with its higher-reading sensor 1 (section 1), so it is more likely anemometer calibration than turbine performance; settling that needs a met mast or a lidar. The turbines on 68.5 m towers (T3 and T6) average
+1.7 % at 7 m/s, the ones on 78.5 m +1.6 %. Per-year curves are in
`results/power_curves_by_year.csv` and per-year AEP ratios in `results/aep_vs_catalogue.csv`.

### 4. Underperformance over time

![performance index](docs/img/performance_index.png)

The monthly power curve index (farm median) swings with the season, 0.92-0.97 in summer
and 1.01-1.06 in winter (the chart shows its 12-month mean), so on its own it cannot
detect changes of a few percent. The neighbour index (blue) has no such farm-wide cycle, but it is not free of the
season either: the sector ratios that define it are a yearly average, while shear and stability, which favour some
positions and hub heights, change with the season. T6 averages 0.981 in winter and
1.020 in the other months.

|  | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| trend vs neighbours [% / year] | -0.24 | -0.08 | -0.13 | -0.06 | +0.11 | -0.27 |
| 95 % interval, autocorrelation allowed for | -0.55 / +0.11 | -0.54 / +0.37 | -0.51 / +0.20 | -0.29 / +0.18 | -0.41 / +0.70 | -1.26 / +0.67 |
| 95 % interval, independent months | -0.50 / +0.05 | -0.41 / +0.24 | -0.46 / +0.16 | -0.29 / +0.18 | -0.25 / +0.51 | -0.83 / +0.27 |
| lag-1 autocorrelation | 0.19 | 0.32 | 0.13 | 0.01 | 0.35 | 0.51 |

Months with the neighbour index below 0.97 are flagged; two or more consecutive flagged months form an
episode. How often noise alone does that depends on the spread and the autocorrelation of each turbine's monthly
index, so the count is compared with simulated AR(1) series that have the turbine's own mean, standard deviation
and lag-1 autocorrelation and no fault:

|  | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| standard deviation of the monthly index | 1.9 % | 2.2 % | 2.3 % | 1.9 % | 2.5 % | 3.4 % |
| lag-1 autocorrelation | 0.23 | 0.32 | 0.15 | 0.02 | 0.36 | 0.51 |
| mean in winter (Dec-Feb) | 1.000 | 1.008 | 0.992 | 0.997 | 0.988 | 0.981 |
| mean in the other months | 0.994 | 0.984 | 1.010 | 0.996 | 1.012 | 1.020 |
| months below 0.97 | 9 % | 19 % | 4 % | 4 % | 7 % | 10 % |
| episodes found | 0 | 4 | 0 | 0 | 1 | 2 |
| episodes expected from noise alone | 0.8 | 2.7 | 0.4 | 0.5 | 0.8 | 1.6 |

Farm: 7 episodes found, 6.8 expected from noise alone, p = 0.52 for at least as many.

Each episode is then cross-checked with the turbine's power curve index relative to the farm in the same months:

| Turbine | Months | Index vs neighbours | Power curve index vs farm | Reading |
|---|---|---|---|---|
| T2 | May - Jun 2016 | 0.968 | 1.005 | not confirmed; it falls in the season in which this turbine's index is always lower (winter / other-month means above) |
| T2 | Apr - May 2018 | 0.967 | 1.006 | not confirmed; it falls in the season in which this turbine's index is always lower (winter / other-month means above) |
| T2 | Aug - Sep 2020 | 0.965 | 1.008 | not confirmed; it falls in the season in which this turbine's index is always lower (winter / other-month means above) |
| T2 | Jul - Aug 2021 | 0.952 | 1.045 | not conclusive: the turbine's sensor ratio moves that year (1.028 in 2019, 1.046 in 2021), so the power curve check is unreliable |
| T5 | Jan - Feb 2021 | 0.964 | 1.005 | not confirmed; it falls in the season in which this turbine's index is always lower (winter / other-month means above) |
| T6 | Dec 2016 - Jan 2017 | 0.936 | 0.997 | not confirmed; it falls in the season in which this turbine's index is always lower (winter / other-month means above) |
| T6 | Dec 2019 - Jan 2020 | 0.964 | 1.002 | not confirmed; it falls in the season in which this turbine's index is always lower (winter / other-month means above) |

### 5. Static yaw misalignment

![yaw misalignment](docs/img/yaw_misalignment.png)

|  | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| vane offset, all years [°] | -7.1 | -7.1 | +1.2 | -5.3 | -2.2 | +0.5 |
| 5-95 % bootstrap over years and days [°] | -19.0 / -3.7 | -22.1 / -3.0 | +0.7 / +1.9 | -53.1 / -1.6 | -2.9 / -1.7 | +0.1 / +0.9 |
| range of the single-year estimates [°] | -12.7 / -2.6 | -14.9 / -2.6 | +0.5 / +3.7 | -82.0 / -0.4 | -2.6 / -1.7 | -0.0 / +0.9 |
| median vane reading [°] | -0.5 | -0.5 | -1.0 | -0.7 | -0.4 | -0.7 |
| misalignment where it runs (offset - median vane) [°] | -6.6 | -6.6 | +2.2 | -4.6 | -1.8 | +1.2 |
| energy cost, fitted curve [%] | 0.43 | 0.38 | 0.05 | 0.19 | 0.17 | 0.01 |
| energy cost, cos² of the misalignment [%] | 1.32 | 1.31 | 0.15 | 0.65 | 0.10 | 0.05 |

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
1.0° on T3 (+4.8° here, +4.1° there) and T6 (+0.8° here, +0.2° there), and disagree on T1 (-5.2° here, +2.4° there) and T5 (-1.5° here, 0.0° there). Neither is an absolute measurement; a
misalignment only one of them finds needs that check with a better reference too.

### 6. Lost energy

![lost energy](docs/img/lost_energy.png)

| Year | Production [MWh] | Lost [MWh] | of which downtime | Energy availability | with SCADA gaps | Capacity factor | Turbine-hours without data |
|---|---|---|---|---|---|---|---|
| 2016 (from 15 Apr) | 18,160 | 193 | 124 | 98.9 % | 98.1 % | 23.6 % | 885 |
| 2017 | 32,561 | 393 | 331 | 98.8 % | 98.3 % | 30.2 % | 633 |
| 2018 | 30,189 | 367 | 351 | 98.8 % | 93.9 % | 28.0 % | 1,894 |
| 2019 | 30,893 | 188 | 161 | 99.4 % | 99.3 % | 28.7 % | 70 |
| 2020 | 36,501 | 716 | 697 | 98.1 % | 97.8 % | 33.8 % | 464 |
| 2021 | 27,913 | 1,214 | 1,196 | 95.8 % | 94.9 % | 25.9 % | 696 |

"With SCADA gaps" adds the operator's (Greenbyte) downtime loss inside the gaps, which this analysis does not
price. In 2021 the longest stops are a 25-day *Manual stop - on site* (Scheduled Maintenance) on T6 from 8 February and an 11-day *Manual stop - on site* (Scheduled Maintenance) on T5 from 4 November. The longest stops of the whole period:

| Turbines | Start | Days | Message (IEC category) | Turbine-hours without SCADA data |
|---|---|---|---|---|
| T6 | 2021-02-08 | 25.0 | Manual stop - on site (Scheduled Maintenance) | 0 |
| all turbines | 2018-10-23 | 11.6 | Overvoltage (Out of Electrical Specification) | 1,550 |
| T5 | 2021-11-04 | 10.9 | Manual stop - on site (Scheduled Maintenance) | 93 |
| T3 | 2020-10-29 | 6.1 | Battery test (Technical Standby) | 2 |
| T6 | 2017-11-11 | 4.6 | Frequency converter error (Forced outage) | 2 |
| T4 | 2020-12-28 | 4.4 | Icing (anemometer) (Out of Environmental Specification) | 0 |

The operator's own system (Greenbyte) attributes 5.6 GWh to downtime over the same period.
2.3 GWh of that falls into the 4,641 turbine-hours of SCADA gaps without any wind data,
which this analysis leaves unallocated instead of guessing. The largest gap, 1,550 turbine-hours
on all turbines, is the *Overvoltage* (Out of Electrical Specification) stop from 23 October 2018 to 3 November 2018: a grid event, which with SCADA data would have counted as a grid
stop. Outside the gaps the estimate here is 7.4 % lower (Greenbyte 3.3 GWh,
here 3.0 GWh of downtime plus grid / park stops).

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
| `pre_cod` | before the commercial operation date (15 Apr 2016) |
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
9 April 2018 and follows only the lower-reading sensor 2 afterwards (section 1). The analysis therefore
rebuilds the mean of sensors 1 and 2 wherever both report, and uses the SCADA signal only where they do not. The
individual sensors are exported from mid-2017 only; before that the SCADA signal is assumed to be the same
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
| expected power | turbine's binned curve from the baseline year (2019) at its normalised nacelle wind speed | median power of the other turbines running normally at the same time (at least 3) x a ratio learned per 10 deg wind direction sector in the baseline year |
| strength | absolute: also sees problems shared by the whole farm | independent of the turbine's anemometer; no farm-wide seasonal cycle |
| weakness | moves with anemometer and signal changes and with the season (stability, turbulence) | blind to problems that hit all turbines at once; a turbine-specific seasonal pattern remains (shear, stability) |

Both are computed as actual / expected energy in normal operation and partial load (100-1500
kW), per month and per year. A month is flagged when `index_nb < 0.97`; two or more consecutive flagged
months form an **episode**. The number of episodes noise alone produces is estimated per turbine from 5,000
simulated AR(1) series with the turbine's own mean, standard deviation and lag-1 autocorrelation. Each episode is
cross-checked with the power curve index of the same months *relative to the farm median*: if that is also low the
turbine converted less wind into power (a performance problem); if it is normal the turbine received less wind
than its neighbours (a flow, wake or shear effect), unless the turbine's anemometers change in those months, which
makes the check unreliable. Long-term drift is the Theil-Sen slope of the monthly `index_nb`; its 95 % interval
is widened by sqrt((1 + r) / (1 - r)) for the lag-1 autocorrelation r of the detrended series (at most
0.51), which scipy's interval assumes to be zero.

### Static yaw misalignment

In partial load (5-10 m/s) the power ratio `P / expected_from_neighbours` is fitted against the nacelle vane
angle with `r = A + R cos(2 (vane - theta))`, which is linear in its coefficients and exact for the usual
cos² dependence of power on the inflow angle. The peak `theta` is the vane reading at which the turbine produces
most, i.e. the static offset of the vane. Uncertainty: 5-95 % of 200 bootstrap resamples, of days for a
single year and of years and then days for the estimate over all years. Normalising by the turbine's own
anemometer instead gives a large spurious offset (+6 to +14 deg on every turbine in 2017), because the nacelle
anemometer reading itself depends on the inflow angle.

### Lost energy

Expected power during stops, curtailment and icing is the turbine's reference curve evaluated at a wind speed
estimated from its neighbours (median of their normalised wind speeds x a per-sector speed-up factor learned in
the baseline year); if fewer than 3 neighbours run normally, the turbine's own anemometer is
used. Lost energy is the positive shortfall `expected - actual`. Records without any wind or power data get no
estimate and are reported as missing hours; actual production during such SCADA gaps is taken from the 10-minute
energy counter, which often keeps running.

## Limitations

- **Nacelle anemometry, not a met mast.** The binning and normalisation follow IEC 61400-12-1, but wind speed
  comes from the nacelle anemometers behind the rotor without a nacelle transfer function (IEC 61400-12-2), so
  the absolute curves are biased (typically optimistic in partial load). Comparisons between turbines and over
  time are the robust use.
- **No independent wind reference.** The farm-wide offset of 2017 and any effect shared by all
  turbines (weather, all anemometers) cannot be attributed without one.
- **The catalogue curve is not a warranty.** The MM92 curve (Open Energy Platform turbine library via
  windpowerlib, originally windenergie-im-binnenland.de) is the published sales curve at 1.225 kg/m³; the
  contractual power curve and its tolerances are not public.
- **Relative references.** `index_nb` cannot see problems that affect every turbine at once and keeps a
  turbine-specific seasonal pattern; both indices are relative to the 2019 baseline, so a turbine that was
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
python -m wind_power_curve run   --years 2016 2017 2018 2019 2020 2021 --baseline-year 2019 --readme README.md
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
