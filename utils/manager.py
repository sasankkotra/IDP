"""Rule-based energy manager deciding actions based on solar, demand, and storage."""

def energy_manager(solar_kw, demand_kw, storage_level_kg, storage_capacity_kg=100.0):
    """Decide: 'electrolyze', 'fuelcell', or 'grid'.

    Rules:
    - If solar > demand: electrolyze (store excess)
    - Else if storage_level > 10% capacity: use fuelcell
    - Else: grid/backup
    """
    try:
        if solar_kw > demand_kw:
            return "electrolyze"
        elif storage_level_kg > 0.1 * storage_capacity_kg:
            return "fuelcell"
        else:
            return "grid"
    except Exception:
        return "grid"
