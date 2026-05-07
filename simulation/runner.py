"""Orchestrates the time-based simulation and returns a DataFrame of results."""
import pandas as pd
import numpy as np
from simulation.solar import generate_solar_profile
from models.electrolyzer import ElectrolyzerState
from models.pressure_storage import PressureStorage
from models.fuelcell import fuelcell_step
from models.bop import compressor_energy_to_fill, aux_losses
from utils.manager import energy_manager


def run_simulation(start="2026-05-01", hours=24,
                   electrolyzer_voltage=1.8, faradaic_eff=0.95,
                   installed_power_kw=50.0, compressor_kwh_per_kg=0.5,
                   fuelcell_eff=0.5):
    idx = pd.date_range(start=start, periods=hours, freq="h")
    solar = generate_solar_profile(idx)

    # instantiate physical models
    electrolyzer = ElectrolyzerState(voltage_v=electrolyzer_voltage,
                                     faradaic_eff=faradaic_eff,
                                     installed_power_kw=installed_power_kw)
    storage = PressureStorage(capacity_kg=100.0, min_threshold_kg=5.0,
                              compressor_kwh_per_kg=compressor_kwh_per_kg)

    rows = []
    for ts in idx:
        solar_kw = float(solar.loc[ts])
        demand_kw = 10.0  # simplified constant demand

        # decision
        action = energy_manager(solar_kw, demand_kw, storage.level, storage_capacity_kg=storage.capacity)

        h2_prod = 0.0
        h2_used = 0.0
        fuel_power = 0.0
        compressor_energy_kwh = 0.0

        if action == "electrolyze":
            # use available solar to electrolyzer (could include curtailment)
            h2_prod, used_power = electrolyzer.step(solar_kw, duration_hr=1.0)
            added, comp_kwh = storage.add(h2_prod)
            compressor_energy_kwh = comp_kwh
            # if storage overflowed, note loss
            overflow = h2_prod - added
        elif action == "fuelcell":
            # discharge to meet demand using fuel cell
            h2_needed = min(storage.level, 1.0)
            h2_used = storage.remove(h2_needed)
            fuel_power = fuelcell_step(h2_used, fuelcell_eff)

        bop_aux = aux_losses()

        rows.append({
            "solar_power_kw": solar_kw,
            "demand_kw": demand_kw,
            "h2_produced_kg": h2_prod,
            "h2_used_kg": h2_used,
            "storage_kg": storage.level,
            "fuelcell_power_kw": fuel_power,
            "compressor_kwh": compressor_energy_kwh,
            "bop_aux_kw": bop_aux,
            "action": action,
        })

    df = pd.DataFrame(rows, index=idx)
    return df
