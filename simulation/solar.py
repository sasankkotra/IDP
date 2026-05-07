"""Solar power input model: generate a 24h profile with variability."""
import numpy as np
import pandas as pd


def generate_solar_profile(index, peak_kw=50.0):
    """Return a pandas Series of solar power (kW) over the given datetime index."""
    hours = len(index)
    # simple bell curve centered at midday
    x = np.linspace(0, 24, hours)
    peak_hour = 12
    sigma = 4.0
    base = peak_kw * np.exp(-0.5 * ((x - peak_hour) / sigma) ** 2)
    # add some noise
    noise = np.random.normal(scale=peak_kw * 0.05, size=hours)
    values = np.maximum(base + noise, 0.0)
    return pd.Series(values, index=index)
