"""Helpers for the BPD stop data (notebooks/02_stops.ipynb)."""

import re

import pandas as pd

from .paths import DATA_RAW

OLD_FILE = "RIPAData.csv"
NEW_FILE = "Berkeley_PD_Stop_Data_2024-Current.csv"

# the new file starts on 2024-01-01, but the old one runs until march 2024
CUTOFF = pd.Timestamp("2024-01-01")

COLUMNS = [
    "record_id",
    "person_num",
    "datetime",
    "duration",
    "stop_type",
    "lat",
    "lon",
    "city",
    "violation_type",
    "warning",
    "citation",
    "result",
]


def load_stops(raw_dir=DATA_RAW):
    """Read the old (RIPA) and new stop files and combine them into one table.

    Old file rows from 2024 on are dropped since the new file has them too.

    Args:
        raw_dir (str or Path): folder with RIPAData.csv and
            Berkeley_PD_Stop_Data_2024-Current.csv, default is data/raw
    Returns:
        DataFrame: one row per person stopped, columns in COLUMNS + "source"
    """
    old = pd.read_csv(f"{raw_dir}/{OLD_FILE}", low_memory=False)
    new = pd.read_csv(f"{raw_dir}/{NEW_FILE}", low_memory=False)

    old = old.rename(
        columns={
            "LEA_RecordID": "record_id",
            "PersonNum": "person_num",
            "DurationOfStop": "duration",
            "TypeOfStop": "stop_type",
            "Latitude": "lat",
            "Longitude": "lon",
            "City": "city",
            "TrafficViolationType": "violation_type",
            "WarningOffense": "warning",
            "CitationForInfraction": "citation",
            "ResultOfStop": "result",
        }
    )
    old["datetime"] = pd.to_datetime(old["DateTimeOfStop"], format="%m/%d/%Y %H:%M")

    new = new.rename(
        columns={
            "LEA_Record_ID": "record_id",
            "PersonNum": "person_num",
            "StopDuration": "duration",
            "TypeOfStopDesc": "stop_type",
            "Latitude": "lat",
            "Longitude": "lon",
            "City": "city",
            "TrafficViolationType": "violation_type",
            "CitationForInfractionOffense": "citation",
            "ResultOfStop": "result",
        }
    )
    new["datetime"] = pd.to_datetime(
        new["StopDate"] + " " + new["StopTime"], format="%m/%d/%Y %H:%M"
    )
    # new file splits warnings into verbal / written, old file doesn't
    new["warning"] = (
        new["VerbalWarningOffense"].astype(object).fillna(new["WrittenWarningOffense"])
    )
    new["stop_type"] = (
        new["stop_type"].str.replace(" Stop", "").str.replace("Vehicular", "Vehicle")
    )
    new["city"] = new["city"].str.title()

    old = old.loc[old["datetime"] < CUTOFF, COLUMNS]
    new = new.loc[new["datetime"] >= CUTOFF, COLUMNS]
    old["source"] = "ripa"
    new["source"] = "new"

    return pd.concat([old, new], ignore_index=True)


def violation_code(text):
    """Get the code from an offense string,
    e.g. "VC 22450(A) FAIL STOP VEH:XWALK/ETC (I)" -> "VC 22450".

    Args:
        text (str): offense text, if there are several (split by |) we use the first one
    Returns:
        str or None: the code, None if missing or no code found
    """
    if not isinstance(text, str):
        return None
    first = text.split("|")[0].strip()
    parts = first.split(" ")
    if len(parts) < 2 or not parts[0].isalpha():
        return None
    # number part only, so "22450(A)" and "21461A" both work
    section = re.match(r"\d+(\.\d+)?", parts[1])
    if section is None:
        return None
    return parts[0] + " " + section.group()


# hand-made from the most common codes in the data, everything else is "other"
VIOLATION_GROUPS = {
    "red light": ["VC 21453"],
    "stop sign": ["VC 22450", "VC 21461", "VC 21457"],
    "phone": ["VC 23123", "VC 23123.5"],
    "speed": ["VC 22350", "VC 22349", "VC 22352", "VC 22356"],
    "fail to yield to ped": ["VC 21950", "VC 21951", "VC 21952", "VC 21954"],
    "turn / lane": [
        "VC 22107",
        "VC 22101",
        "VC 22100",
        "VC 21658",
        "VC 21651",
        "VC 21460",
        "VC 21801",
        "VC 22106",
        "VC 21657",
        "VC 21800",
        "VC 21802",
        "VC 22102",
    ],
    "license / registration": [
        "VC 4000",
        "VC 5200",
        "VC 5201",
        "VC 5202",
        "VC 5204",
        "VC 12500",
        "VC 14601",
        "VC 14601.1",
        "VC 14601.2",
        "VC 16028",
        "VC 12951",
    ],
}


def violation_group(code):
    """Map a code like "VC 21453" to a violation group (see VIOLATION_GROUPS).

    VC 24000-28999 is all equipment stuff (lights, plates, seatbelts...).

    Args:
        code (str): output of violation_code
    Returns:
        str: group name, "equipment", "other", or "unknown" if code is missing
    """
    if pd.isna(code):
        return "unknown"
    for group, codes in VIOLATION_GROUPS.items():
        if code in codes:
            return group
    law, section = code.split(" ")
    if law == "VC" and 24000 <= float(section) < 29000:
        return "equipment"
    return "other"


# most severe first
OUTCOMES = ["arrest", "cite and release", "citation", "warning", "other", "no action"]


def worst_outcome(result):
    """Most severe outcome of a stop (order in OUTCOMES).

    Args:
        result (str): raw ResultOfStop value, can have several results
    Returns:
        str: one of OUTCOMES, missing -> "no action"
    """
    if not isinstance(result, str):
        return "no action"
    # can't just split on "|", one of the labels ("Noncriminal transport ...") has a | in it
    text = result.lower()
    if "arrest" in text:
        return "arrest"
    if "in-field cite" in text:
        return "cite and release"
    if "citation" in text:
        return "citation"
    if "warning" in text:
        return "warning"
    if text.strip() == "no action":
        return "no action"
    return "other"


def time_of_day(hour):
    """Bin an hour into night (0-5), morning (6-9), midday (10-15),
    evening (16-19) or late evening (20-23).

    Args:
        hour (int): 0-23
    Returns:
        str: name of the bin
    """
    if hour < 0 or hour > 23:
        raise ValueError(f"hour should be 0-23, got {hour}")
    if hour < 6:
        return "night"
    if hour < 10:
        return "morning"
    if hour < 16:
        return "midday"
    if hour < 20:
        return "evening"
    return "late evening"
