# src/sesc_smbm/simulate_field.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, Optional

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class DemoParams:
    """
    Demonstration-only parameters.
    These are NOT calibrated thesis values.
    """
    field_area_m2: float = 1000.0
    bund_height_mm: float = 150.0
    initial_water_mm: float = 30.0

    percolation_mm_day: float = 4.0       # constant percolation loss
    drain_coeff: float = 0.08             # outflow coefficient per day (simple linear reservoir)

    sesc_enabled: bool = True
    target_ponding_mm: float = 40.0       # toy target ponding depth under SESC
    max_irrigation_mm_day: float = 25.0   # cap to avoid unrealistic demo irrigation


def _parse_params(params: Optional[Dict[str, Any]]) -> DemoParams:
    if not params:
        return DemoParams()
    # only pick known keys; ignore unknown keys to keep demo robust
    allowed = {f.name for f in DemoParams.__dataclass_fields__.values()}  # type: ignore
    clean = {k: v for k, v in params.items() if k in allowed}
    return DemoParams(**clean)


def run_single_field(
    dates: Iterable[pd.Timestamp],
    precip_mm: Iterable[float],
    et0_mm: Iterable[float],
    params: Optional[Dict[str, Any]] = None,
) -> pd.DataFrame:
    """
    Run a toy paddy-field daily water balance demonstration.

    Inputs:
      - dates: iterable of datetime-like
      - precip_mm: daily precipitation [mm/day]
      - et0_mm: daily reference evapotranspiration ET0 [mm/day]
      - params: dict of DemoParams overrides

    Output columns (minimum contract for examples/run_demo.py):
      - date
      - ponding_mm

    Notes:
      - Demonstration only. Not intended to reproduce thesis results.
      - No external data I/O.
    """
    p = _parse_params(params)

    dates = pd.to_datetime(pd.Series(list(dates)))
    precip = np.asarray(list(precip_mm), dtype=float)
    et0 = np.asarray(list(et0_mm), dtype=float)

    if not (len(dates) == len(precip) == len(et0)):
        raise ValueError("dates, precip_mm, et0_mm must have the same length.")

    n = len(dates)
    ponding = np.zeros(n, dtype=float)
    irrigation = np.zeros(n, dtype=float)
    outflow = np.zeros(n, dtype=float)

    # state
    h = float(p.initial_water_mm)

    for i in range(n):
        # Inputs
        rain = max(0.0, float(precip[i]))
        et = max(0.0, float(et0[i]))

        # --- Simple SESC toy rule: maintain target ponding with capped irrigation ---
        irr = 0.0
        if p.sesc_enabled:
            deficit = max(0.0, p.target_ponding_mm - h)
            irr = min(deficit, p.max_irrigation_mm_day)

        # --- Losses ---
        perc = max(0.0, p.percolation_mm_day)         # constant percolation
        # simple drainage proportional to current ponding
        q = p.drain_coeff * max(0.0, h)

        # Update water depth
        h = h + rain + irr - et - perc - q

        # Enforce physical bounds (0 to bund height)
        h = float(np.clip(h, 0.0, p.bund_height_mm))

        ponding[i] = h
        irrigation[i] = irr
        outflow[i] = q

    # Avoid FutureWarning: prefer numpy datetime64 via dates.to_numpy(dtype="datetime64[ns]")
    return pd.DataFrame(
        {
            "date": dates.to_numpy(dtype="datetime64[ns]"),
            "ponding_mm": np.round(ponding, 3),
            "irrigation_mm": np.round(irrigation, 3),
            "outflow_mm": np.round(outflow, 3),
        }
    )
