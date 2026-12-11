import numpy as np
import pandas as pd

from traffic_tools.calls import call_code, load_calls, traffic_group


def test_call_code():
    assert call_code("CFS 23103 - Reckless Vehicle") == "23103"
    assert call_code("CFS TRFHAZ - Traffic Hazard") == "TRFHAZ"
    assert call_code("CFS 20002 - Hit & Run Prop.") == "20002"


def test_call_code_without_prefix():
    assert call_code("VREL - Vehicle Release") == "VREL"


def test_call_code_missing():
    assert call_code(None) is None
    assert call_code(np.nan) is None
    assert call_code("") is None


def test_traffic_group():
    assert traffic_group("1181") == "collision"
    assert traffic_group("20001") == "hit and run"
    assert traffic_group("23152") == "dangerous driving"
    assert traffic_group("TRFHAZ") == "traffic hazard"
    assert traffic_group("PRKVIO") == "parking"


def test_traffic_group_not_traffic():
    # officer-initiated traffic stops and thefts are not calls about traffic danger
    assert traffic_group("T") is None
    assert traffic_group("10851") is None
    assert traffic_group(None) is None
    assert traffic_group(np.nan) is None


def write_fake_file(folder):
    raw = pd.DataFrame({
        "Incident_Number": ["2024-01", "2024-02", "2024-03"],
        # 08:30 UTC in january is 00:30 PST, 02:00 UTC on july 1 is 19:00 PDT on june 30
        "CreateDatetime": ["2024/01/15 08:30:00+00", "2024/07/01 02:00:00+00", None],
        "Call_Type": ["CFS 23103 - Reckless Vehicle", "CFS 1181 - Minor Injuries", "CFS 415 - Disturbance"],
        "Source": ["911 Call", "Telephone", "Telephone"],
        "Progress": ["In Progress", "Just Prior", "Cold Report"],
        "Priority": ["Level 2", "Level 1", "Level 4"],
        "Dispositions": ["MDT Narrative Only", "Collision Report", None],
        "Block_Address": ["2500 DURANT AVE", "UNIVERSITY AVE  &  ACTON ST", "1600 OXFORD ST"],
        "City": ["BERKELEY", "BERKELEY", "BERKELEY"],
        "ZIP_Code": [94704, 94702, 94709],
        "NonBerkeley_Address": [None, None, None],
        "ObjectId": [1, 2, 3],
    })
    raw.to_csv(folder / "callsforservice_csv.csv", index=False)


def test_load_calls(tmp_path):
    write_fake_file(tmp_path)
    calls = load_calls(tmp_path)
    # the row without a time is dropped
    assert list(calls["incident"]) == ["2024-01", "2024-02"]
    # utc -> local, winter is 8 hours behind and summer 7
    assert calls.loc[0, "datetime"] == pd.Timestamp("2024-01-15 00:30:00")
    assert calls.loc[1, "datetime"] == pd.Timestamp("2024-06-30 19:00:00")
    assert calls["datetime"].dt.tz is None
    assert calls.loc[1, "address"] == "UNIVERSITY AVE  &  ACTON ST"
