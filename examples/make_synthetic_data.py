# examples/make_synthetic_data.py
from __future__ import annotations

import numpy as np
import pandas as pd


def make_synthetic_weather(
    start_date: str = "2020-01-01",
    n_days: int = 365,
    seed: int = 42,
) -> pd.DataFrame:
    """
    Create synthetic daily weather for demonstrations only.

    Columns:
      - date: ISO date
      - precip_mm: daily total precipitation [mm/day]
      - et0_mm: reference evapotranspiration ET0 [mm/day]

    Notes:
      - This is synthetic (not real station data).
      - It is not intended to reproduce any thesis results.
    """
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start=start_date, periods=n_days, freq="D")

    # --- Precip: zero-inflated gamma-like amounts (very common for rainfall demo) ---
    wet_prob = 0.35 + 0.15 * np.sin(2 * np.pi * (np.arange(n_days) / 365.0 - 0.10))
    wet_prob = np.clip(wet_prob, 0.05, 0.85)
    is_wet = rng.random(n_days) < wet_prob

    # Gamma-distributed wet-day amounts
    shape_k = 1.8
    scale_theta = 6.0
    precip_wet = rng.gamma(shape=shape_k, scale=scale_theta, size=n_days)
    precip_mm = np.where(is_wet, precip_wet, 0.0)

    # --- ET0: seasonal sinusoid + noise, clipped to plausible daily range ---
    # Winter low, summer high
    day_of_year = dates.dayofyear.to_numpy()
    seasonal = 2.5 + 2.0 * np.sin(2 * np.pi * (day_of_year - 80) / 365.0)  # ~0.5 to 4.5
    noise = rng.normal(loc=0.0, scale=0.4, size=n_days)
    et0_mm = np.clip(seasonal + noise, 0.2, 7.0)

    df = pd.DataFrame(
        {
            "date": dates.strftime("%Y-%m-%d"),
            "precip_mm": np.round(precip_mm, 3),
            "et0_mm": np.round(et0_mm, 3),
        }
    )
    return df


def main() -> None:
    df = make_synthetic_weather()
    from pathlib import Path
    out_path = Path(__file__).resolve().parent / "sample_weather_daily.csv"
    df.to_csv(out_path, index=False)
    print(f"[OK] Wrote synthetic demo weather to: {out_path}")
    print(df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
