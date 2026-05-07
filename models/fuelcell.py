"""Fuel cell model converting hydrogen usage to electrical power."""


def fuelcell_step(h2_used_kg, efficiency=0.5):
    """Return power output in kW for 1 hour from hydrogen used.

    Power (kW) = Hydrogen_Used (kg) * 33.3 (kWh/kg) * efficiency
    (for 1 hour interval)
    """
    if h2_used_kg <= 0 or efficiency <= 0:
        return 0.0
    energy_kwh = h2_used_kg * 33.3 * efficiency
    # per hour, so kW equals kWh for 1 hour
    return energy_kwh
