"""Estimate consumption rate and days of gas remaining using a least-squares trend."""
from config import CYLINDER_CAPACITY_KG, TARE_WEIGHT_KG, PREDICTION_WINDOW_HOURS


def gas_left_kg(total_weight_kg):
    return max(0.0, total_weight_kg - TARE_WEIGHT_KG)


def level_percent(total_weight_kg):
    return min(100.0, round(100 * gas_left_kg(total_weight_kg) / CYLINDER_CAPACITY_KG, 1))


def consumption_kg_per_day(history):
    """history: list of Reading objects (oldest first). Returns kg/day or None if too little data."""
    window = history[-PREDICTION_WINDOW_HOURS:]
    if len(window) < 12:
        return None
    t0 = window[0].timestamp
    xs = [(r.timestamp - t0).total_seconds() / 86400 for r in window]   # days
    ys = [gas_left_kg(r.total_weight_kg) for r in window]
    n = len(xs)
    mean_x, mean_y = sum(xs) / n, sum(ys) / n
    denom = sum((x - mean_x) ** 2 for x in xs)
    if denom == 0:
        return None
    slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / denom
    return max(0.0, -slope)   # kg consumed per day


def days_remaining(history):
    rate = consumption_kg_per_day(history)
    if not rate:
        return None
    return round(gas_left_kg(history[-1].total_weight_kg) / rate, 1)
