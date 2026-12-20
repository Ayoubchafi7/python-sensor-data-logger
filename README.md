# Python Sensor Data Logger

Simulated temperature/humidity readings with CSV export, statistics,
anomaly detection and a chart — an IoT data pipeline in pure software.

**In 30 seconds:** problem — sensor data needs collecting, checking and
summarising in repeatable steps. Result — 60 readings (seed 42):
min 18.2 °C, max 32.0 °C, mean 25.2 °C, 19 warnings, 0 anomalies.
Start — `python3 sensor_logger.py --count 60 --seed 42`.

![Sensor chart](docs/images/chart.png)

**Design decision:** a fixed random seed and separate
collect / analyse / output functions. Every run is reproducible and
each step is testable on its own; the trade-off is simulated data
instead of a real sensor.

## What it does

- Simulates sensor readings with a configurable count and random seed, so
  every run is reproducible
- Writes readings to CSV with timestamps and high-temperature warnings
- Detects anomalies with a z-score method: temperatures far from the mean
  are flagged as `ANOMALY`
- Prints summary statistics: minimum, maximum, mean and warning count
- Command-line interface with type hints, dataclasses and unit tests
- Plots temperature and humidity as a chart, with warnings marked
- Settings from a JSON config file; command-line options override it

## Architecture

```text
collect() -> detect_anomalies() -> summarise() / write_csv() / plot_chart()
```

Each step is a separate, testable function: data collection, analysis and
output do not mix.

## Usage

```bash
python3 sensor_logger.py --count 60 --output sensor_data.csv
python3 sensor_logger.py --config config.example.json
python3 sensor_logger.py --config config.example.json --count 10
```

The config file (`config.example.json`) holds count, seed, output path,
chart path, warning threshold and z-score threshold. Command-line
options override config values, so the last command collects 10 readings
with the other settings from the file.

## Example output

```text
$ python3 sensor_logger.py --count 60 --seed 42 --output sensor_data.csv
Readings: 60  Min: 18.2°C  Max: 32.0°C  Mean: 25.2°C  Warnings: 19  Anomalies: 0
Saved to sensor_data.csv
```

![Example output](docs/images/example_output.png)

## Chart

Temperature (red) and humidity (blue) for 60 simulated readings
(seed 42). The dashed line is the 28 °C warning threshold; orange
crosses mark warnings. 19 of the 60 readings are above the threshold.

## Run tests

```bash
pip install -r requirements.txt
PYTHONPATH=. pytest -q
```

## What I learned

- Why a fixed random seed matters for reproducible sensor simulations
- How a simple z-score can flag faulty readings without a trained model
- Keeping collection, analysis and export separate makes code testable
- A config file with command-line overrides is how real IoT devices
  separate settings from code
- Two y-axes let temperature and humidity share one chart

## Next steps

- Store readings in the SQL sensor database
- Read real sensor values over a serial connection

## Author

Ayoub Chafi — Applied Artificial Intelligence, specialisation
KI & Embedded Systems, FH Westküste
