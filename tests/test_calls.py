import numpy as np
import pandas as pd
import pytest

from traffic_tools.calls import (
    call_code,
    caller_type,
    clean_street,
    load_calls,
    place_name,
    season,
    street_names,
    traffic_group,
)
from traffic_tools.utils import mercator_to_latlon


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


def test_caller_type():
    assert caller_type("911 Call") == "public"
    assert caller_type("Telephone") == "public"
    assert caller_type("OnLine") == "public"
    assert caller_type("Officer Initiated") == "officer"
    assert caller_type("On View") == "officer"
    assert caller_type("Alarm") == "other"
    assert caller_type(None) == "other"
    assert caller_type(np.nan) == "other"


def test_clean_street():
    # the collision file's spelling becomes the calls file's spelling
    assert clean_street("Adeline Street") == "ADELINE ST"
    assert clean_street("San Pablo Avenue") == "SAN PABLO AVE"
    assert clean_street("Allston Wy") == "ALLSTON WAY"
    assert clean_street("MLK Jr Way") == "MARTIN LUTHER KING JR WAY"
    # names from the calls file do not change
    assert clean_street("UNIVERSITY AVE") == "UNIVERSITY AVE"
    assert clean_street("THE ALAMEDA") == "THE ALAMEDA"
    assert clean_street("MARTIN LUTHER KING JR WAY") == "MARTIN LUTHER KING JR WAY"


def test_place_name_same_for_both_files():
    assert place_name("Berkeley Wy & MLK Jr Way") == place_name(
        "BERKELEY WAY  &  MARTIN LUTHER KING JR WAY"
    )
    assert place_name("Adeline Street & Harmon Street") == "ADELINE ST & HARMON ST"


def test_mercator_to_latlon():
    # (0, 0) is where the equator meets the prime meridian
    lat, lon = mercator_to_latlon(0, 0)
    assert lat == pytest.approx(0)
    assert lon == pytest.approx(0)
    # a point of the collision file, Adeline St & Harmon St in south Berkeley
    lat, lon = mercator_to_latlon(-13611162.156479, 4558214.009118)
    assert lat == pytest.approx(37.848, abs=0.002)
    assert lon == pytest.approx(-122.271, abs=0.002)
    # arrays work too
    lat, lon = mercator_to_latlon(
        np.array([0.0, 20037508.342789244]), np.array([0.0, 0.0])
    )
    assert list(np.round(lon, 6)) == [0.0, 180.0]


def test_street_names_block():
    assert street_names("2500 DURANT AVE") == ["DURANT AVE"]
    assert street_names("2100 MARTIN LUTHER KING JR WAY") == [
        "MARTIN LUTHER KING JR WAY"
    ]
    # the street itself starts with a number
    assert street_names("1700 4TH ST") == ["4TH ST"]


def test_street_names_intersection():
    assert street_names("UNIVERSITY AVE  &  ACTON ST") == ["ACTON ST", "UNIVERSITY AVE"]
    assert street_names("ACTON ST & UNIVERSITY AVE") == ["ACTON ST", "UNIVERSITY AVE"]


def test_street_names_missing():
    assert street_names(None) == []
    assert street_names(np.nan) == []
    assert street_names("  ") == []


def test_place_name():
    # the same intersection written both ways gets one label
    assert place_name("UNIVERSITY AVE  &  ACTON ST") == "ACTON ST & UNIVERSITY AVE"
    assert place_name("ACTON ST & UNIVERSITY AVE") == "ACTON ST & UNIVERSITY AVE"
    assert place_name("2500  DURANT AVE") == "2500 DURANT AVE"
    assert place_name(None) is None


def test_season():
    assert season(12) == "winter"
    assert season(1) == "winter"
    assert season(3) == "spring"
    assert season(8) == "summer"
    assert season(11) == "fall"
    with pytest.raises(ValueError):
        season(13)


def write_fake_file(folder):
    raw = pd.DataFrame(
        {
            "Incident_Number": ["2024-01", "2024-02", "2024-03"],
            # 08:30 UTC in january is 00:30 PST, 02:00 UTC on july 1 is 19:00 PDT on june 30
            "CreateDatetime": [
                "2024/01/15 08:30:00+00",
                "2024/07/01 02:00:00+00",
                None,
            ],
            "Call_Type": [
                "CFS 23103 - Reckless Vehicle",
                "CFS 1181 - Minor Injuries",
                "CFS 415 - Disturbance",
            ],
            "Source": ["911 Call", "Telephone", "Telephone"],
            "Progress": ["In Progress", "Just Prior", "Cold Report"],
            "Priority": ["Level 2", "Level 1", "Level 4"],
            "Dispositions": ["MDT Narrative Only", "Collision Report", None],
            "Block_Address": [
                "2500 DURANT AVE",
                "UNIVERSITY AVE  &  ACTON ST",
                "1600 OXFORD ST",
            ],
            "City": ["BERKELEY", "BERKELEY", "BERKELEY"],
            "ZIP_Code": [94704, 94702, 94709],
            "NonBerkeley_Address": [None, None, None],
            "ObjectId": [1, 2, 3],
        }
    )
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
