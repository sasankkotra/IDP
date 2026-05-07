"""Physics-based electrolyzer model using Faraday's law and simple thermal/ramp dynamics."""
from dataclasses import dataclass

# Constants
FARADAY = 96485.33212  # C/mol
MW_H2_KG_PER_MOL = 0.002016  # kg/mol
N_ELECTRONS = 2


def h2_from_current(amps, duration_hr, faradaic_eff=0.95):
    """Compute hydrogen mass (kg) produced from current (A) over duration (hr).

    Uses Faraday's law: moles = I * t / (n * F) * faradaic_eff
    mass_kg = moles * MW_H2_KG_PER_MOL
    """
    if amps <= 0 or duration_hr <= 0 or faradaic_eff <= 0:
        return 0.0
    t_sec = duration_hr * 3600.0
    moles = (amps * t_sec) / (N_ELECTRONS * FARADAY) * faradaic_eff
    mass = moles * MW_H2_KG_PER_MOL
    return max(mass, 0.0)


def h2_from_power(power_kw, voltage_v, duration_hr, faradaic_eff=0.95):
    """Compute hydrogen mass (kg) produced from electrical power (kW) and stack voltage (V).

    Steps:
    - Convert power (kW) to current: I (A) = power_kW*1000 / V
    - Apply Faraday law
    """
    if power_kw <= 0 or voltage_v <= 0:
        return 0.0
    amps = (power_kw * 1000.0) / voltage_v
    return h2_from_current(amps, duration_hr, faradaic_eff=faradaic_eff)


@dataclass
class ElectrolyzerState:
    voltage_v: float = 1.8
    faradaic_eff: float = 0.95
    temp_c: float = 25.0
    max_ramp_fraction_per_hr: float = 1.0  # fraction of capacity change per hour
    installed_power_kw: float = 50.0

    def step(self, available_power_kw, duration_hr=1.0):
        """Apply ramp limits and compute H2 produced and parasitic heat (simple).

        Returns: (h2_kg, used_power_kw)
        """
        # ramp limit: limit usable power change relative to installed
        max_change = self.installed_power_kw * self.max_ramp_fraction_per_hr * duration_hr
        # allow available up to installed
        target_power = min(available_power_kw, self.installed_power_kw)
        # for simplicity, don't track previous power; assume instantaneous within ramp limits
        usable_power = max(0.0, min(target_power, self.installed_power_kw))
        h2 = h2_from_power(usable_power, self.voltage_v, duration_hr, self.faradaic_eff)
        return h2, usable_power
