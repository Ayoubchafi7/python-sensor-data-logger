# Python Sensor Data Logger

A small, well-structured Python project that simulates temperature and
humidity sensor readings, stores them as CSV and analyses them. It models
the data pipeline of an IoT sensor node in pure software, without hardware.

## What it does

- Simulates sensor readings with a configurable count and random seed, so
  every run is reproducible
- Writes readings to CSV with timestamps and high-temperature warnings
- Detects anomalies with a z-score method: temperatures far from the mean
  are flagged as `ANOMALY`
- Prints summary statistics: minimum, maximum, mean and warning count
- Command-line interface with type hints, dataclasses and unit tests

## Architecture

```text
collect() -> detect_anomalies() -> summarise() / write_csv()
```

Each step is a separate, testable function: data collection, analysis and
output do not mix.

## Usage

```bash
python3 sensor_logger.py --count 60 --output sensor_data.csv
```

## Example output

```text
$ python3 sensor_logger.py --count 60 --seed 42 --output sensor_data.csv
Readings: 60  Min: 18.2°C  Max: 32.0°C  Mean: 25.2°C  Warnings: 19  Anomalies: 0
Saved to sensor_data.csv
```

![Example output](docs/images/example_output.png)

## Run tests

```bash
pip install pytest
PYTHONPATH=. pytest -q
```

## What I learned

- Why a fixed random seed matters for reproducible sensor simulations
- How a simple z-score can flag faulty readings without a trained model
- Keeping collection, analysis and export separate makes code testable

## Next steps

- Plot the readings as a chart in the README
- Configuration file instead of command-line arguments only
- Store readings in the SQL sensor database

## Author

Ayoub Chafi — Applied Artificial Intelligence, specialisation
KI & Embedded Systems, FH Westküste
