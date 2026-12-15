# Python Sensor Data Logger

A small, well-structured Python project that simulates temperature and humidity
sensor readings, stores them as CSV and analyses them.

## Features
- Simulated sensor readings with configurable count and random seed
- CSV export with timestamps and high-temperature warnings
- Summary statistics: minimum, maximum, mean and warning count
- Command-line interface, type hints, dataclasses and unit tests

## Usage
```bash
python3 sensor_logger.py --count 60 --output sensor_data.csv
python3 -m pytest tests/
```

## Skills shown
Python, data processing, CSV, statistics, CLI design, testing

## Author
Ayoub Chafi — Applied Artificial Intelligence, specialisation Embedded Systems

## Anomaly detection

Readings are checked with a z-score method: temperatures far from the mean
are flagged as `ANOMALY` in the CSV output.

## Architecture

```text
collect() -> detect_anomalies() -> summarise() / write_csv()
```

## Run tests

```bash
pip install pytest
PYTHONPATH=. pytest -q
```
