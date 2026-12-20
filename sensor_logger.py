"""Sensor data logger: simulate, store and analyse temperature/humidity readings."""
from __future__ import annotations
import argparse, csv, json, random, statistics
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path

HIGH_TEMP_C = 28.0
DEFAULTS = {
    "count": 60,
    "seed": None,
    "output": "sensor_data.csv",
    "chart": None,
    "high_temp_c": HIGH_TEMP_C,
    "z_threshold": 2.0,
}

@dataclass
class Reading:
    time: str
    temperature_c: float
    humidity_percent: float
    warning: str = ""

def read_sensor(rng: random.Random) -> tuple[float, float]:
    return round(rng.uniform(18, 32), 1), round(rng.uniform(30, 75), 1)

def collect(count: int, seed: int | None = None,
            high_temp_c: float = HIGH_TEMP_C) -> list[Reading]:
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
            warning="HIGH_TEMP" if temp > high_temp_c else ""))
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

def plot_chart(readings: list[Reading], path: Path,
               high_temp_c: float = HIGH_TEMP_C) -> None:
    """Save a chart: temperature and humidity over time, warnings marked."""
    if not readings:
        raise ValueError("readings must not be empty")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    x = list(range(len(readings)))
    temps = [r.temperature_c for r in readings]
    hums = [r.humidity_percent for r in readings]
    warn_x = [i for i, r in enumerate(readings) if r.warning]
    warn_y = [readings[i].temperature_c for i in warn_x]

    fig, ax_temp = plt.subplots(figsize=(10, 4.5))
    ax_temp.plot(x, temps, color="#c0392b", linewidth=1.8, label="Temperature (°C)")
    ax_temp.axhline(high_temp_c, color="#c0392b", linestyle="--", linewidth=1,
                    label=f"Warning threshold ({high_temp_c:g} °C)")
    if warn_x:
        ax_temp.scatter(warn_x, warn_y, color="#e67e22", marker="x", s=70,
                        linewidths=2, label="Warning / anomaly", zorder=5)
    ax_temp.set_xlabel("Reading (one per minute)")
    ax_temp.set_ylabel("Temperature (°C)", color="#c0392b")
    ax_temp.tick_params(axis="y", labelcolor="#c0392b")
    ax_temp.grid(True, alpha=0.3)

    ax_hum = ax_temp.twinx()
    ax_hum.plot(x, hums, color="#2471a3", linewidth=1.4, alpha=0.85,
                label="Humidity (%)")
    ax_hum.set_ylabel("Humidity (%)", color="#2471a3")
    ax_hum.tick_params(axis="y", labelcolor="#2471a3")

    lines, labels = ax_temp.get_legend_handles_labels()
    lines2, labels2 = ax_hum.get_legend_handles_labels()
    ax_temp.legend(lines + lines2, labels + labels2, loc="upper left", fontsize=8)
    ax_temp.set_title("Simulated sensor readings")
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)

def load_config(path: Path) -> dict:
    """Load settings from a JSON config file. Unknown keys are an error."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("config must be a JSON object")
    unknown = set(data) - set(DEFAULTS)
    if unknown:
        raise ValueError(f"unknown config keys: {sorted(unknown)}")
    return data

def merge_settings(config: dict, cli: dict) -> dict:
    """Defaults, then config file, then command line (CLI wins)."""
    settings = dict(DEFAULTS)
    settings.update(config)
    settings.update({k: v for k, v in cli.items() if v is not None})
    if not isinstance(settings["count"], int) or settings["count"] <= 0:
        raise ValueError("count must be a positive integer")
    if settings["seed"] is not None and not isinstance(settings["seed"], int):
        raise ValueError("seed must be an integer or null")
    if settings["z_threshold"] <= 0:
        raise ValueError("z_threshold must be positive")
    return settings

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=None,
                        help="JSON config file; command-line options override it")
    parser.add_argument("--count", type=int, default=None)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--chart", type=Path, default=None,
                        help="also save a chart image to this path")
    parser.add_argument("--high-temp-c", type=float, default=None)
    parser.add_argument("--z-threshold", type=float, default=None)
    args = parser.parse_args()
    try:
        config = load_config(args.config) if args.config else {}
        cli = {"count": args.count, "seed": args.seed,
               "output": str(args.output) if args.output else None,
               "chart": str(args.chart) if args.chart else None,
               "high_temp_c": args.high_temp_c, "z_threshold": args.z_threshold}
        settings = merge_settings(config, cli)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    readings = collect(settings["count"], settings["seed"], settings["high_temp_c"])
    detect_anomalies(readings, settings["z_threshold"])
    write_csv(readings, Path(settings["output"]))
    if settings["chart"]:
        plot_chart(readings, Path(settings["chart"]), settings["high_temp_c"])
    s = summarise(readings)
    print(f"Readings: {s['count']}  Min: {s['min_c']}°C  Max: {s['max_c']}°C  "
          f"Mean: {s['mean_c']}°C  Warnings: {s['warnings']}  Anomalies: {s['anomalies']}")
    print(f"Saved to {settings['output']}")
    if settings["chart"]:
        print(f"Chart saved to {settings['chart']}")

if __name__ == "__main__":
    main()
