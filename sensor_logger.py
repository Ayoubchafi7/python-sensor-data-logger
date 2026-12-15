"""Sensor data logger: simulate, store and analyse temperature/humidity readings."""
from __future__ import annotations
import argparse, csv, random, statistics
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path

HIGH_TEMP_C = 28.0

@dataclass
class Reading:
    time: str
    temperature_c: float
    humidity_percent: float
    warning: str = ""

def read_sensor(rng: random.Random) -> tuple[float, float]:
    return round(rng.uniform(18, 32), 1), round(rng.uniform(30, 75), 1)

def collect(count: int, seed: int | None = None) -> list[Reading]:
    if count <= 0:
        raise ValueError('count must be positive')
    rng = random.Random(seed)
    start = datetime.now().replace(second=0, microsecond=0)
    readings = []
    for i in range(count):
        temp, hum = read_sensor(rng)
        readings.append(Reading(
            time=(start + timedelta(minutes=i)).isoformat(timespec="minutes"),
            temperature_c=temp, humidity_percent=hum,
            warning="HIGH_TEMP" if temp > HIGH_TEMP_C else ""))
    return readings

def detect_anomalies(readings: list[Reading], z_threshold: float = 2.0) -> list[Reading]:
    """Flag readings whose temperature is a statistical outlier (z-score)."""
    if z_threshold <= 0:
        raise ValueError('z_threshold must be positive')
    temps = [r.temperature_c for r in readings]
    if len(temps) < 3:
        return []
    mean = statistics.mean(temps)
    stdev = statistics.pstdev(temps)
    if stdev == 0:
        return []
    anomalies = []
    for reading in readings:
        z_score = abs(reading.temperature_c - mean) / stdev
        if z_score > z_threshold:
            reading.warning = "HIGH_TEMP+ANOMALY" if reading.warning == "HIGH_TEMP" else "ANOMALY"
            anomalies.append(reading)
    return anomalies

def summarise(readings: list[Reading]) -> dict:
    if not readings:
        raise ValueError("readings must not be empty")
    temps = [r.temperature_c for r in readings]
    return {"count": len(readings), "min_c": min(temps), "max_c": max(temps),
            "mean_c": round(statistics.mean(temps), 1),
            "warnings": sum(1 for r in readings if "HIGH_TEMP" in r.warning),
            "anomalies": sum(1 for r in readings if "ANOMALY" in r.warning)}

def write_csv(readings: list[Reading], path: Path) -> None:
    if not readings:
        raise ValueError("readings must not be empty")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(asdict(readings[0]).keys()))
        writer.writeheader()
        writer.writerows(asdict(r) for r in readings)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=60)
    parser.add_argument("--output", type=Path, default=Path("sensor_data.csv"))
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    if args.count <= 0:
        parser.error("--count must be positive")
    readings = collect(args.count, args.seed)
    detect_anomalies(readings)
    write_csv(readings, args.output)
    s = summarise(readings)
    print(f"Readings: {s['count']}  Min: {s['min_c']}°C  Max: {s['max_c']}°C  "
          f"Mean: {s['mean_c']}°C  Warnings: {s['warnings']}  Anomalies: {s['anomalies']}")
    print(f"Saved to {args.output}")

if __name__ == "__main__":
    main()
