"""Sensor layer.

SimulatedSensors lets the whole system run on a laptop without hardware.
HardwareSensors is a skeleton showing where real load cell / gas sensor code goes.
"""
import math
import random
from dataclasses import dataclass
from datetime import datetime, timedelta

from config import CYLINDER_CAPACITY_KG, TARE_WEIGHT_KG


@dataclass
class Reading:
    timestamp: datetime
    total_weight_kg: float   # cylinder + gas, from the load cell
    gas_ppm: float           # LPG concentration in air, from the gas sensor


class SimulatedSensors:
    """Generates realistic hourly readings: daily cooking peaks, sensor noise, rare leaks."""

    def __init__(self, start=None, seed=42, leak_at_hour=None, leak_duration=3):
        self.rng = random.Random(seed)
        self.time = start or datetime(2026, 1, 1, 0, 0)
        self.gas_kg = CYLINDER_CAPACITY_KG
        self.leak_at_hour = leak_at_hour
        self.leak_duration = leak_duration
        self.hours_elapsed = 0

    def _hourly_usage_kg(self):
        hour = self.time.hour
        # cooking peaks in the morning and evening
        peak = 0.0
        for centre, weight in ((7, 0.55), (13, 0.25), (19, 0.60)):
            peak += weight * math.exp(-((hour - centre) ** 2) / 2.0)
        return max(0.0, peak * 0.09 + self.rng.uniform(0, 0.002))

    def replace_cylinder(self):
        self.gas_kg = CYLINDER_CAPACITY_KG

    def read(self):
        self.gas_kg = max(0.0, self.gas_kg - self._hourly_usage_kg())
        total = TARE_WEIGHT_KG + self.gas_kg + self.rng.gauss(0, 0.02)  # load cell noise

        ppm = max(0.0, self.rng.gauss(25, 6))                           # clean-air baseline
        if self.leak_at_hour is not None:
            start = self.leak_at_hour
            if start <= self.hours_elapsed < start + self.leak_duration:
                ppm += self.rng.uniform(1200, 2000)                     # leak spike

        reading = Reading(self.time, round(total, 3), round(ppm, 1))
        self.time += timedelta(hours=1)
        self.hours_elapsed += 1
        return reading


class HardwareSensors:
    """Skeleton for real hardware (e.g. Raspberry Pi + HX711 load cell + MQ-6 via MCP3008).

    Fill in read() with your own wiring/library code, then use it in main.py
    instead of SimulatedSensors. Only describe hardware here that you actually used.
    """

    def read(self):
        raise NotImplementedError(
            "Add your HX711 (weight) and MQ-6 (gas) reading code here and return a Reading."
        )
