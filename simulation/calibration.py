"""Calibration helpers: simple grid-search to fit electrolyzer parameters to reference data.

This module implements a lightweight grid-search (no external deps) to fit
`faradaic_eff` and `compressor_kwh_per_kg` by minimizing RMSE of hydrogen
production (or storage) between the model and a reference CSV exported from UniSim.
"""
import numpy as np
import pandas as pd
from simulation.runner import run_simulation


def rmse(a, b):
    a = np.asarray(a)
    b = np.asarray(b)
    return np.sqrt(np.mean((a - b) ** 2))


def grid_search_fit(ref_df, start="2026-05-01", hours=24,
                    voltage_v=1.8, faradaic_range=(0.85, 0.99),
                    compressor_range=(0.1, 1.0), steps=10):
    """Search grid for best (faradaic_eff, compressor_kwh_per_kg).

    ref_df must be a DataFrame indexed by datetime and containing a column
    named `h2_produced_kg` or `storage_kg` to compare against.
    Returns best_params dict and a results DataFrame with RMSE values.
    """
    # prepare reference series
    if "h2_produced_kg" in ref_df.columns:
        ref_series = ref_df["h2_produced_kg"].values
    elif "storage_kg" in ref_df.columns:
        ref_series = ref_df["storage_kg"].values
    else:
        raise ValueError("Reference dataframe must contain 'h2_produced_kg' or 'storage_kg'")

    far_vals = np.linspace(faradaic_range[0], faradaic_range[1], steps)
    comp_vals = np.linspace(compressor_range[0], compressor_range[1], steps)

    best = None
    records = []
    for fe in far_vals:
        for ck in comp_vals:
            sim = run_simulation(start=start, hours=hours,
                                 electrolyzer_voltage=voltage_v,
                                 faradaic_eff=fe,
                                 compressor_kwh_per_kg=ck)
            # align lengths
            sim = sim.reset_index(drop=True)
            # compare on h2_produced_kg
            sim_vals = sim["h2_produced_kg"].values
            # if lengths mismatch, truncate to min
            n = min(len(sim_vals), len(ref_series))
            score = rmse(sim_vals[:n], ref_series[:n])
            records.append({"faradaic_eff": fe, "compressor_kwh_per_kg": ck, "rmse": score})
            if best is None or score < best["rmse"]:
                best = {"faradaic_eff": fe, "compressor_kwh_per_kg": ck, "rmse": score}

    results = pd.DataFrame.from_records(records)
    return best, results
