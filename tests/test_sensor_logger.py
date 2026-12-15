import pytest
from sensor_logger import collect, summarise, detect_anomalies, write_csv, Reading

def test_collect_count_and_seed():
    assert len(collect(10, seed=42)) == 10
    assert collect(5, seed=1)[0].temperature_c == collect(5, seed=1)[0].temperature_c

def test_summarise():
    rows = [Reading("t", 20.0, 40), Reading("t", 30.0, 50, "HIGH_TEMP")]
    s = summarise(rows)
    assert s == {"count": 2, "min_c": 20.0, "max_c": 30.0, "mean_c": 25.0, "warnings": 1, "anomalies": 0}

def test_detect_anomalies():
    rows = [Reading("t", 20.0, 40) for _ in range(20)] + [Reading("t", 40.0, 40)]
    anomalies = detect_anomalies(rows)
    assert len(anomalies) == 1 and anomalies[0].warning == "ANOMALY"

def test_invalid_input():
    with pytest.raises(ValueError):
        collect(0)
    with pytest.raises(ValueError):
        summarise([])
    with pytest.raises(ValueError):
        detect_anomalies([], z_threshold=0)

def test_write_csv_creates_parent(tmp_path):
    out = tmp_path / "sub" / "data.csv"
    write_csv([Reading("t", 20.0, 40)], out)
    assert "temperature_c" in out.read_text()

def test_collect_negative_and_empty_csv():
    with pytest.raises(ValueError):
        collect(-3)
    with pytest.raises(ValueError):
        write_csv([], __import__("pathlib").Path("x.csv"))

def test_high_temp_kept_with_anomaly():
    rows = [Reading("t", 20.0, 40) for _ in range(20)] + [Reading("t", 40.0, 40, "HIGH_TEMP")]
    anomalies = detect_anomalies(rows)
    assert anomalies[0].warning == "HIGH_TEMP+ANOMALY"
