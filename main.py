"""AI-Based LPG Monitoring System - simulation entry point.

Run:  python main.py --days 60 --leak-at-hour 500
"""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from config import GAS_DANGER_PPM, GAS_WARNING_PPM, LOW_LEVEL_PERCENT, READINGS_FILE, REFILL_LEAD_DAYS
from sensors import SimulatedSensors
from predictor import days_remaining, level_percent
from alerts import AlertManager
from booking import BookingService


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--days", type=int, default=60, help="days to simulate (1 reading per hour)")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--leak-at-hour", type=int, default=None, help="hour index at which a gas leak starts")
    args = p.parse_args()

    sensors = SimulatedSensors(seed=args.seed, leak_at_hour=args.leak_at_hour)
    alerts, booking = AlertManager(), BookingService()
    history, rows = [], []

    for _ in range(args.days * 24):
        r = sensors.read()
        history.append(r)
        pct, left = level_percent(r.total_weight_kg), days_remaining(history)

        # 1) Leak detection
        if r.gas_ppm >= GAS_DANGER_PPM:
            alerts.send("leak_danger", "DANGER", f"Possible gas leak! {r.gas_ppm} ppm. Ventilate and shut the regulator.", r.timestamp)
        elif r.gas_ppm >= GAS_WARNING_PPM:
            alerts.send("leak_warning", "WARNING", f"Elevated gas level: {r.gas_ppm} ppm.", r.timestamp)

        # 2) Low level / predictive refill booking (one booking per cylinder)
        if pct <= LOW_LEVEL_PERCENT:
            if booking.book(r.timestamp, "low_level", pct, left):
                alerts.send("refill", "INFO", f"Gas level low ({pct}%). Refill booked.", r.timestamp)
        elif left is not None and left <= REFILL_LEAD_DAYS:
            if booking.book(r.timestamp, "predicted_empty", pct, left):
                alerts.send("refill", "INFO", f"About {left} days of gas left ({pct}%). Refill booked.", r.timestamp)

        # 3) Delivery -> replace cylinder
        if booking.delivered(r.timestamp):
            sensors.replace_cylinder()
            history.clear()
            print(f"DELIVERY -> new cylinder installed at {r.timestamp:%Y-%m-%d %H:%M}")

        rows.append([r.timestamp, r.total_weight_kg, pct, left, r.gas_ppm])

    os.makedirs(os.path.dirname(READINGS_FILE), exist_ok=True)
    with open(READINGS_FILE, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["timestamp", "total_weight_kg", "level_percent", "days_remaining", "gas_ppm"])
        w.writerows(rows)
    print(f"\nDone. {len(rows)} readings saved to {READINGS_FILE}")


if __name__ == "__main__":
    main()
