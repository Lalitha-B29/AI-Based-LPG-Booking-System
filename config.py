"""Central settings. Adjust these to match your cylinder and your sensor calibration."""

# Cylinder (domestic LPG cylinder: 14.2 kg gas, ~15 kg empty - check the label on YOUR cylinder)
CYLINDER_CAPACITY_KG = 14.2
TARE_WEIGHT_KG = 15.0

# Refill rules
LOW_LEVEL_PERCENT = 10        # safety net: book if gas level falls to this percent
REFILL_LEAD_DAYS = 5          # book if predicted days remaining <= this (delivery takes time)
PREDICTION_WINDOW_HOURS = 72  # how much recent history is used to estimate consumption

# Leak detection (MQ-series sensor, values in ppm; calibrate on real hardware)
GAS_WARNING_PPM = 300
GAS_DANGER_PPM = 1000

# Alerts
ALERT_COOLDOWN_HOURS = 6      # do not repeat the same alert type within this time

# Files
READINGS_FILE = "data/readings.csv"
BOOKINGS_FILE = "data/bookings.csv"
ALERT_LOG_FILE = "logs/alerts.log"
