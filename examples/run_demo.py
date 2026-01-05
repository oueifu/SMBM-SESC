# examples/run_demo.py
from __future__ import annotations

import pathlib
import pandas as pd
import matplotlib.pyplot as plt

# CHANGE THIS import to match your public package API.
# For example:
# from sesc_smbm.simulate_field import run_single_field
try:
    from sesc_smbm.simulate_field import run_single_field  # type: ignore
except Exception as e:
    raise SystemExit(
        "Could not import run_single_field from sesc_smbm.simulate_field.\n"
        "Make sure you created src/sesc_smbm/simulate_field.py and exposed the function.\n"
        f"Original error: {e}"
    )


def main() -> None:
    """
    Demonstration only.
    - Uses synthetic weather (NOT real station data).
    - Uses demo parameters (NOT calibrated thesis values).
    - Produces illustrative plots (NOT thesis figures).
    """

    here = pathlib.Path(__file__).resolve().parent
    weather_path = here / "sample_weather_daily.csv"
    if not weather_path.exists():
        raise SystemExit(
            f"Missing {weather_path.name}. Run:\n"
            f"  python {here/'make_synthetic_data.py'}\n"
            "to generate synthetic demo data."
        )

    df_w = pd.read_csv(weather_path)
    df_w["date"] = pd.to_datetime(df_w["date"])

    # --- Demo-only parameters (intentionally not your thesis-calibrated values) ---
    # Keep these generic and non-identifying.
    demo_params = {
        "field_area_m2": 1000.0,          # toy area
        "bund_height_mm": 150.0,          # toy bund height
        "initial_water_mm": 30.0,         # toy initial ponding
        "percolation_mm_day": 4.0,        # toy percolation
        "drain_coeff": 0.08,              # toy drainage coefficient
        "sesc_enabled": True,             # turn on rule logic if your function supports it
    }

    # --- Run model ---
    # Expected return: DataFrame with at least date + ponding water depth (or storage)
    # Example expected columns:
    #   date, ponding_mm, outflow_mm, irrigation_mm
    out = run_single_field(
        dates=df_w["date"],
        precip_mm=df_w["precip_mm"],
        et0_mm=df_w["et0_mm"],
        params=demo_params,
    )

    # --- Minimal plot: ponding depth ---
    # If your output uses different column names, adapt here.
    if "date" not in out.columns:
        raise SystemExit("Model output must contain a 'date' column for plotting.")
    if "ponding_mm" not in out.columns:
        raise SystemExit("Model output must contain a 'ponding_mm' column (demo convention).")

    plt.figure()
    plt.plot(out["date"], out["ponding_mm"])
    plt.title("SESC-SMBM Demo (synthetic weather, demo parameters)")
    plt.xlabel("Date")
    plt.ylabel("Ponding water depth [mm]")
    plt.tight_layout()

    fig_path = here / "demo_ponding.png"
    plt.savefig(fig_path, dpi=160)
    print(f"[OK] Saved demo figure to: {fig_path}")

    # Optional: show quick stats so people see it ran
    print(out.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
