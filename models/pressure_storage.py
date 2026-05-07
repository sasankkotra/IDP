"""Pressure-based storage approximation with compressor energy estimate."""


class PressureStorage:
    def __init__(self, capacity_kg=100.0, min_threshold_kg=5.0, compressor_kwh_per_kg=0.5):
        self.capacity = float(capacity_kg)
        self.min_threshold = float(min_threshold_kg)
        self.level = 0.0
        self.compressor_kwh_per_kg = float(compressor_kwh_per_kg)

    def add(self, kg):
        if kg <= 0:
            return 0.0, 0.0
        space = self.capacity - self.level
        added = min(space, kg)
        self.level += added
        energy = added * self.compressor_kwh_per_kg
        return added, energy

    def remove(self, kg):
        if kg <= 0:
            return 0.0
        removed = min(self.level, kg)
        self.level -= removed
        return removed

    def is_low(self):
        return self.level < self.min_threshold

    def is_full(self):
        return self.level >= self.capacity
