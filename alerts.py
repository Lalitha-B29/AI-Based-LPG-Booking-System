"""Alert handling with a cooldown so the same alert is not repeated every hour."""
import os
from datetime import timedelta

from config import ALERT_COOLDOWN_HOURS, ALERT_LOG_FILE


class AlertManager:
    def __init__(self):
        self.last_sent = {}
        os.makedirs(os.path.dirname(ALERT_LOG_FILE), exist_ok=True)
        open(ALERT_LOG_FILE, "w").close()

    def send(self, kind, level, message, now):
        last = self.last_sent.get(kind)
        if last and now - last < timedelta(hours=ALERT_COOLDOWN_HOURS):
            return False
        self.last_sent[kind] = now
        line = f"{now:%Y-%m-%d %H:%M} [{level}] {message}"
        print("ALERT ->", line)
        with open(ALERT_LOG_FILE, "a") as f:
            f.write(line + "\n")
        # Extend here: SMS / email / Telegram / buzzer, for example.
        return True
