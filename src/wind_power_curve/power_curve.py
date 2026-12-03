"""Power curves following the method of IEC 61400-12-1: air density normalisation, 0.5 m/s binning, AEP.

The standard measures wind speed with a met mast in front of the turbine. Here the nacelle anemometer is used
instead (as SCADA-based analyses must), so the binning and normalisation follow IEC 61400-12-1 but the absolute
curve carries the nacelle anemometer's bias; comparisons between turbines and over time are the main use.

The formulas are those of the res-asset-kpi library (``res_asset_kpi.wind``), re-exported here under the names
the rest of the package uses; this module adds the catalogue curve of the Kelmarsh turbines.

Usage:
    rho = air_density(temp_c=df["temp_c"], elevation_m=230.0)
    ws_n = normalise_wind_speed(df["wind_speed"], rho)
    curve = bin_power_curve(ws_n, df["power_kw"])
    aep = aep_rayleigh(curve["ws"], curve["power_kw"], mean_ws=7.0)
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from res_asset_kpi.wind import (  # noqa: F401
    BIN_WIDTH,
    RHO_0,
    aep_rayleigh,
    air_density,
    bin_power_curve,
    database_complete,
    normalise_wind_speed,
    standard_pressure,
)
from res_asset_kpi.wind import curve_power as interpolate  # noqa: F401

# Senvion MM92 (2050 kW) catalogue power curve at 1.225 kg/m3, kW, 1 m/s steps.
# Source: Open Energy Platform wind turbine library as distributed with windpowerlib (oedb/power_curves.csv),
# originally from windenergie-im-binnenland.de. This is the published sales curve, not a contractual warranty.
MM92_CURVE = pd.Series(
    [0.0, 22.0, 93.1, 207.2, 388.2, 642.7, 991.2, 1355.7, 1780.0, 2012.6, 2048.0]
    + [2055.0] * 13,
    index=np.arange(2.0, 26.0),
    name="power_kw",
).rename_axis("ws")
RATED_KW = 2050.0
