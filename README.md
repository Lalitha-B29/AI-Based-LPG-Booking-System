# AI-Based LPG Monitoring System

A Python system that monitors LPG cylinder level and gas concentration, raises leak alerts, and **predicts when the cylinder will run out so a refill can be booked automatically**.

> **Note:** This repository runs on a **sensor simulator** so anyone can test the logic without hardware. `HardwareSensors` in `src/sensors.py` is where real load cell and gas sensor code plugs in. The booking step is simulated: it logs the request to a CSV file and does not contact a real gas agency.

## Features
- **Real-time level tracking** from load cell weight (total weight minus empty cylinder weight)
- **Leak detection** with warning and danger thresholds from a gas sensor reading (ppm)
- **Automated alerts** with a cooldown so the same alert is not repeated every hour
- **Predictive refill booking**: a least-squares trend over recent readings estimates consumption (kg/day) and days remaining
- **Delivery simulation**: a new cylinder is installed after a booking and monitoring restarts

## How it works
```
Sensors (weight, gas ppm)
        |
        v
  Predictor  ->  level %, kg/day, days remaining
        |
        v
  Rules: leak? low level? days left <= 5?
        |
        +--> AlertManager (console + logs/alerts.log)
        +--> BookingService (data/bookings.csv)
```

## Project structure
```
ai-lpg-monitoring-system/
├── main.py              # run the simulation
├── requirements.txt
├── src/
│   ├── config.py        # cylinder size, thresholds, file paths
│   ├── sensors.py       # SimulatedSensors + HardwareSensors skeleton
│   ├── predictor.py     # level % and days-remaining estimate
│   ├── alerts.py        # alerts with cooldown
│   └── booking.py       # simulated refill booking
└── data/
    ├── readings.csv     # sample output (hourly readings)
    └── bookings.csv     # sample output (bookings)
```

## Run it
Requires Python 3.8+ and no extra packages.
```bash
python main.py --days 90 --leak-at-hour 500
```
Options: `--days` (days to simulate, 1 reading per hour), `--seed`, `--leak-at-hour` (hour at which a leak starts).

Sample output:
```
ALERT -> 2026-01-21 20:00 [DANGER] Possible gas leak! 1710.1 ppm. Ventilate and shut the regulator.
BOOKING -> refill requested at 2026-02-06 18:00 (predicted_empty); delivery due 2026-02-07 18:00
ALERT -> 2026-02-06 18:00 [INFO] About 5.0 days of gas left (11.9%). Refill booked.
DELIVERY -> new cylinder installed at 2026-02-07 18:00
```

## Configuration
Edit `src/config.py`: cylinder capacity and empty weight, `LOW_LEVEL_PERCENT`, `REFILL_LEAD_DAYS`, and the leak thresholds `GAS_WARNING_PPM` / `GAS_DANGER_PPM`. The ppm thresholds are illustrative and need calibration for a real sensor.

## Using real hardware
Implement `HardwareSensors.read()` in `src/sensors.py` to return a `Reading(timestamp, total_weight_kg, gas_ppm)`, then use it in `main.py` in place of `SimulatedSensors`. Typical parts: a load cell with an HX711 amplifier and an MQ-series gas sensor, on a Raspberry Pi or Arduino.

## Possible improvements
- SMS, email, or Telegram alerts
- A real gas agency booking API
- A Power BI or Streamlit dashboard on `data/readings.csv`
- A better forecasting model that accounts for weekday and weekend usage

## Tech stack
Python (standard library), IoT sensor integration, CSV data logging
