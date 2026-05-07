"""Balance-of-Plant (BoP) models: compressors, pumps, auxiliaries."""


def compressor_energy_to_fill(kg_h2, kwh_per_kg=0.5):
    """Estimate compressor energy (kWh) to compress given kg H2 produced per hour.

    kwh_per_kg is an empirical parameter (default 0.5 kWh/kg).
    """
    if kg_h2 <= 0:
        return 0.0
    return kg_h2 * kwh_per_kg


def pump_power(pumps_on=True, pump_kw=0.1):
    return pump_kw if pumps_on else 0.0


def aux_losses(baseload_kw=0.2):
    return baseload_kw
