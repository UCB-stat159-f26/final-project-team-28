import numpy as np
import pandas as pd
import pytest

from traffic_tools.collisions import (
    COLLISION_FILE,
    cause_group,
    collision_mode,
    load_collisions,
    mercator_to_wgs84,
    pcf_code,
    severity_label,
)


def test_mercator_to_wgs84_single():
    lat, lon = mercator_to_wgs84(-13611162.156, 4558214.009)
    assert lat == pytest.approx(37.8497, abs=0.001)
    assert lon == pytest.approx(-122.2712, abs=0.001)


def test_mercator_to_wgs84_array():
    lat, lon = mercator_to_wgs84(
        [-13611162.0, -13610000.0],
        [4558214.0, 4560000.0],
    )
    assert len(lat) == 2
    assert all(37 < la < 38 for la in lat)
    assert all(-123 < lo < -122 for lo in lon)


def test_mercator_to_wgs84_nan():
    lat, lon = mercator_to_wgs84(np.nan, np.nan)
    assert np.isnan(lat)
    assert np.isnan(lon)


def test_pcf_code():
    assert pcf_code("VC 22350: Unsafe speed for prevailing conditions") == "VC 22350"
    assert pcf_code("VC 21801(a): Failure to yield before left turn") == "VC 21801(a)"
    assert pcf_code("VC 21650.1: Bicycle operating on wrong side") == "VC 21650.1"
    assert pcf_code("BMC 10.20.020: Obedience to traffic barriers") == "BMC 10.20.020"


def test_pcf_code_missing():
    assert pcf_code("Other") is None
    assert pcf_code("Unknown / Not Stated") is None
    assert pcf_code(None) is None
    assert pcf_code(np.nan) is None


def test_cause_group():
    assert cause_group("Speed Laws") == "speed"
    assert cause_group("Pedestrians") == "pedestrian"
    assert cause_group("Alcohol, DUI, Drug Offenses") == "DUI"
    assert cause_group("Right of Way") == "right of way"
    assert cause_group("Stopping, Standing, Park") == "other"
    assert cause_group(None) == "other"
    assert cause_group(np.nan) == "other"


def test_severity_label():
    assert severity_label("Fatal") == "fatal"
    assert severity_label("Serious Injury") == "serious"
    assert severity_label("Minor Injury") == "minor"
    assert severity_label("Possible Injury") == "possible"
    assert severity_label("No Injury") == "none"
    assert severity_label("Unspecified Injury") == "unspecified"
    assert severity_label(None) == "none"


def test_collision_mode():
    assert collision_mode("1 Car, 1 Pedestrian") == "pedestrian"
    assert collision_mode("1 Bicycle, 1 Car") == "bicycle"
    assert collision_mode("1 Electric Skateboard, 1 Car") == "bicycle"
    assert collision_mode("2 Car") == "vehicle"
    assert collision_mode("1 Car, 1 Parked Vehicle") == "vehicle"
    assert collision_mode(None) == "vehicle"


def _write_fake_collision_csv(folder):
    """Write a minimal collision CSV for testing load_collisions."""
    rows = pd.DataFrame(
        {
            "DateTime": ["1/2/2022 3:38:00 AM", None],
            "Date": ["2022-01-01", None],
            "Time": ["19:38:00", None],
            "Month": [1.0, None],
            "Year": [2022.0, None],
            "Day of Week": [5.0, None],
            "Hour": [19.0, None],
            "Accident Location": ["Ashby Avenue & San Pablo Avenue", "Unknown"],
            "PCF Description": [
                "VC 22350: Unsafe speed for prevailing conditions",
                "Other",
            ],
            "PCF Category": ["Speed Laws", "Other"],
            "Involved Objects": ["1 Car, 1 Pedestrian", "2 Car"],
            "Party at Fault": ["Driver", "Driver"],
            "Suspected Serious Injury": [1, 0],
            "Suspected Minor Injury": [0, 0],
            "Suspected Possible Injury": [0, 0],
            "Injury Severity": ["Serious Injury", "No Injury"],
            "ObjectId": [1, 2],
            "x": [-13611162.156, -13610000.0],
            "y": [4558214.009, 4560000.0],
        }
    )
    rows.to_csv(folder / COLLISION_FILE, index=False)


def test_load_collisions(tmp_path):
    _write_fake_collision_csv(tmp_path)
    df = load_collisions(tmp_path)
    assert len(df) == 1
    assert df.iloc[0]["year"] == 2022
    assert df.iloc[0]["severity"] == "serious"
    assert df.iloc[0]["pcf_code"] == "VC 22350"
    assert 37 < df.iloc[0]["lat"] < 38
    assert -123 < df.iloc[0]["lon"] < -122
