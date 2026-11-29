"""Refill booking.

This is a SIMULATED booking service: it records the request to a CSV file.
Connect it to a real gas agency API/IVRS only if you actually implement that.
"""
import csv
import os
from datetime import timedelta

from config import BOOKINGS_FILE


class BookingService:
    def __init__(self, delivery_delay_hours=24):
        self.delivery_delay = timedelta(hours=delivery_delay_hours)
        self.pending_until = None
        os.makedirs(os.path.dirname(BOOKINGS_FILE), exist_ok=True)
        with open(BOOKINGS_FILE, "w", newline="") as f:
            csv.writer(f).writerow(["booked_at", "reason", "level_percent", "days_left", "delivery_due"])

    def has_pending(self):
        return self.pending_until is not None

    def book(self, now, reason, level_percent, days_left):
        if self.has_pending():
            return False
        self.pending_until = now + self.delivery_delay
        with open(BOOKINGS_FILE, "a", newline="") as f:
            csv.writer(f).writerow([now, reason, level_percent, days_left, self.pending_until])
        print(f"BOOKING -> refill requested at {now:%Y-%m-%d %H:%M} ({reason}); delivery due {self.pending_until:%Y-%m-%d %H:%M}")
        return True

    def delivered(self, now):
        """Returns True once when the pending delivery arrives."""
        if self.pending_until and now >= self.pending_until:
            self.pending_until = None
            return True
        return False
