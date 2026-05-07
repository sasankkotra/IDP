"""Electrolyzer model: converts power input to hydrogen mass."""

def electrolyzer_step(power_kw, efficiency=0.7, duration_hr=1.0):
    """Compute hydrogen produced in kg for given power input (kW).

    Formula: H2_kg = (Power_kW * Efficiency * Time_hr) / 50
    """
    if power_kw <= 0 or efficiency <= 0:
        return 0.0
    energy_kwh = power_kw * duration_hr
    h2 = (energy_kwh * efficiency) / 50.0
    return max(h2, 0.0)
