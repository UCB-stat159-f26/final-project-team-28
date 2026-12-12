import numpy as np
import pandas as pd
import pytest

from traffic_tools.stops import (
    load_stops,
    time_of_day,
    violation_code,
    violation_group,
    worst_outcome,
)
from traffic_tools.utils import to_grid


def test_violation_code():
    assert violation_code("VC 22450(A) FAIL STOP VEH:XWALK/ETC (I)") == "VC 22450"
    assert violation_code("VC 23123.5(A) NO HND HLD DEVICE W/DRIVE (I)") == "VC 23123.5"
    assert violation_code("VC 5202 LICENSE PLATE DISPLAY VIO (I)") == "VC 5202"


def test_violation_code_letter_after_number():
    assert violation_code("VC 21461A FAIL OBEY SIGN (I)") == "VC 21461"


def test_violation_code_takes_first_of_several():
    text = "VC 4000(A)(1) NO REG:VEH/TRAILER/ETC (I)|VC 16028(A) FAIL PROVE FIN RSP (I)"
    assert violation_code(text) == "VC 4000"


def test_violation_code_missing():
    assert violation_code(None) is None
    assert violation_code(np.nan) is None
    assert violation_code("") is None
    assert violation_code("AA NA - XX COMMUNITY CARETAKING (X)") is None


def test_violation_group():
    assert violation_group("VC 21453") == "red light"
    assert violation_group("VC 23123.5") == "phone"
    assert violation_group("VC 21950") == "fail to yield to ped"
    assert violation_group("VC 24252") == "equipment"
    assert violation_group("VC 27315") == "equipment"
    assert violation_group("VC 38300") == "other"
    assert violation_group("PC 602") == "other"
    assert violation_group(None) == "unknown"
    assert violation_group(np.nan) == "unknown"


def test_worst_outcome():
    assert worst_outcome("Verbal warning") == "warning"
    assert worst_outcome("Warning (verbal or written)") == "warning"
    assert worst_outcome("Citation for infraction") == "citation"
    assert (
        worst_outcome("Citation for infraction| Custodial arrest without warrant")
        == "arrest"
    )
    assert (
        worst_outcome("Verbal warning| In-field cite and release") == "cite and release"
    )
    assert worst_outcome("No action") == "no action"
    assert worst_outcome("Psychiatric hold (W&I Code 5150 or 5585.20)") == "other"
    assert worst_outcome(None) == "no action"


def test_time_of_day():
    assert time_of_day(0) == "night"
    assert time_of_day(5) == "night"
    assert time_of_day(6) == "morning"
    assert time_of_day(12) == "midday"
    assert time_of_day(17) == "evening"
    assert time_of_day(23) == "late evening"
    with pytest.raises(ValueError):
        time_of_day(24)


def test_to_grid():
    lat, lon = to_grid(37.8687, -122.2681)
    assert lat == pytest.approx(37.865)
    assert lon == pytest.approx(-122.27)
    # a point right on the edge belongs to that cell, not the one below
    lat, lon = to_grid([37.87, 37.8749], [-122.27, -122.2651])
    assert list(lat) == [37.87, 37.87]
    assert list(lon) == [-122.27, -122.27]


def write_fake_files(folder):
    old = pd.DataFrame(
        {
            "LEA_RecordID": ["A1", "A2"],
            "PersonNum": [1, 1],
            "DateTimeOfStop": ["12/31/2023 23:00", "01/05/2024 10:00"],
            "DurationOfStop": [10, 5],
            "TypeOfStop": ["Vehicle", "Vehicle"],
            "Latitude": [37.87, 37.86],
            "Longitude": [-122.27, -122.26],
            "City": ["Berkeley", "Berkeley"],
            "TrafficViolationType": ["Moving violation", None],
            "WarningOffense": ["VC 21453(A) FAIL STOP LINE/ETC AT RED (I)", None],
            "CitationForInfraction": [None, None],
            "ResultOfStop": ["Warning (verbal or written)", "No action"],
        }
    )
    new = pd.DataFrame(
        {
            "LEA_Record_ID": ["B1"],
            "PersonNum": [1],
            "StopDate": ["01/05/2024"],
            "StopTime": ["10:00"],
            "StopDuration": [5],
            "TypeOfStopDesc": ["Vehicular Stop"],
            "Latitude": [37.86],
            "Longitude": [-122.26],
            "City": ["BERKELEY"],
            "TrafficViolationType": ["Moving violation"],
            "VerbalWarningOffense": [None],
            "WrittenWarningOffense": ["VC 22350 UNSAFE SPEED:PREVAIL COND (I)"],
            "CitationForInfractionOffense": [None],
            "ResultOfStop": ["Written warning"],
        }
    )
    old.to_csv(folder / "RIPAData.csv", index=False)
    new.to_csv(folder / "Berkeley_PD_Stop_Data_2024-Current.csv", index=False)


def test_load_stops(tmp_path):
    write_fake_files(tmp_path)
    stops = load_stops(tmp_path)
    # A2 is in 2024 so it should come from the new file only
    assert list(stops["record_id"]) == ["A1", "B1"]
    assert list(stops["source"]) == ["ripa", "new"]
    assert stops.loc[1, "stop_type"] == "Vehicle"
    assert stops.loc[1, "city"] == "Berkeley"
    assert stops.loc[1, "warning"].startswith("VC 22350")
    assert stops["datetime"].dt.year.tolist() == [2023, 2024]
