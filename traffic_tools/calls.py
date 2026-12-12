"""Helpers for the BPD calls for service data (notebooks/03_calls_for_service.ipynb)."""

import re

import pandas as pd

from .paths import DATA_RAW

CALLS_FILE = "callsforservice_csv.csv"

# CreateDatetime is stored in UTC, the stop and collision data use local time
LOCAL_TZ = "America/Los_Angeles"


def load_calls(raw_dir=DATA_RAW):
    """Read the calls for service file, rename the columns and convert the time to local time.

    Rows without a time (about 0.02%) are dropped.

    Args:
        raw_dir (str or Path): folder with callsforservice_csv.csv, default is data/raw
    Returns:
        DataFrame: one row per incident with columns incident, datetime (Berkeley local time),
            call_type, source, progress, priority, disposition, address, zip
    """
    raw = pd.read_csv(f"{raw_dir}/{CALLS_FILE}", low_memory=False)
    calls = raw.rename(
        columns={
            "Incident_Number": "incident",
            "Call_Type": "call_type",
            "Source": "source",
            "Progress": "progress",
            "Priority": "priority",
            "Dispositions": "disposition",
            "Block_Address": "address",
            "ZIP_Code": "zip",
        }
    )
    utc = pd.to_datetime(
        calls["CreateDatetime"], format="%Y/%m/%d %H:%M:%S+00", utc=True
    )
    calls["datetime"] = utc.dt.tz_convert(LOCAL_TZ).dt.tz_localize(None)
    calls = calls[calls["datetime"].notna()]
    cols = [
        "incident",
        "datetime",
        "call_type",
        "source",
        "progress",
        "priority",
        "disposition",
        "address",
        "zip",
    ]
    return calls[cols].reset_index(drop=True)


def call_code(call_type):
    """Get the code from a call type, e.g. "CFS 23103 - Reckless Vehicle" -> "23103".

    Args:
        call_type (str): raw Call_Type value
    Returns:
        str or None: the code without the "CFS " prefix, None if missing
    """
    if not isinstance(call_type, str) or not call_type.strip():
        return None
    code = call_type.split(" - ")[0].strip()
    if code.startswith("CFS "):
        code = code[4:].strip()
    return code


# traffic-related call codes, everything else is not about traffic
TRAFFIC_GROUPS = {
    "collision": ["1180", "1181", "1182", "1183"],
    "hit and run": ["20001", "20002"],
    "dangerous driving": ["23103", "23109", "23152"],
    "traffic hazard": ["TRFHAZ"],
    "parking": ["PRKVIO", "1124"],
}

# the groups that are about danger on the road (parking complaints are not)
DANGER_GROUPS = ["collision", "hit and run", "dangerous driving", "traffic hazard"]


def traffic_group(code):
    """Map a call code like "23103" to a traffic group (see TRAFFIC_GROUPS).

    Args:
        code (str): output of call_code
    Returns:
        str or None: group name, None if the call is not traffic-related or the code is missing
    """
    if pd.isna(code):
        return None
    for group, codes in TRAFFIC_GROUPS.items():
        if code in codes:
            return group
    return None


PUBLIC_SOURCES = [
    "911 Call",
    "Telephone",
    "OnLine",
    "Cellular",
    "Voice over Internet Protocol",
    "CHP Transfer",
    "CHP",
]
OFFICER_SOURCES = ["Officer Initiated", "On View", "Traffic Stop"]


def caller_type(source):
    """Who started the call: a member of the public or an officer.

    Args:
        source (str): raw Source value, e.g. "911 Call" or "Officer Initiated"
    Returns:
        str: "public", "officer", or "other" (alarms, unlabeled and missing sources)
    """
    if source in PUBLIC_SOURCES:
        return "public"
    if source in OFFICER_SOURCES:
        return "officer"
    return "other"


# the collision file writes street types in full ("Adeline Street"), the calls file abbreviates them
STREET_TYPES = {
    "STREET": "ST",
    "AVENUE": "AVE",
    "AV": "AVE",
    "WY": "WAY",
    "BOULEVARD": "BLVD",
    "ROAD": "RD",
    "DRIVE": "DR",
    "PLACE": "PL",
    "COURT": "CT",
    "LANE": "LN",
    "TERRACE": "TER",
    "TERR": "TER",
    "HIGHWAY": "HWY",
    "SQUARE": "SQ",
}


def clean_street(name):
    """Write a street name the way the calls file does: upper case with a short street type.

    "Adeline Street" -> "ADELINE ST", "Allston Wy" -> "ALLSTON WAY",
    "MLK Jr Way" -> "MARTIN LUTHER KING JR WAY". Names from the calls file come back unchanged.

    Args:
        name (str): a street name, or a block address like "2500 Durant Avenue"
    Returns:
        str: the cleaned name
    """
    words = name.upper().replace(".", "").split()
    if words and words[-1] in STREET_TYPES:
        words[-1] = STREET_TYPES[words[-1]]
    name = " ".join(words)
    if name.startswith(("MLK", "MARTIN LUTHER KING")):
        return "MARTIN LUTHER KING JR WAY"
    return name


def street_names(address):
    """Street names in a block address.

    "2500 DURANT AVE" -> ["DURANT AVE"], and an intersection like
    "UNIVERSITY AVE  &  ACTON ST" -> ["ACTON ST", "UNIVERSITY AVE"] (sorted).
    Names go through clean_street, so the collision file's locations give the same names.

    Args:
        address (str): raw Block_Address value
    Returns:
        list of str: one street for a block, two for an intersection, empty if missing
    """
    if not isinstance(address, str) or not address.strip():
        return []
    parts = [clean_street(p) for p in address.split("&")]
    parts = [p for p in parts if p]
    if len(parts) > 1:
        return sorted(set(parts))
    # drop the block number, "1700 4TH ST" -> "4TH ST"
    return [re.sub(r"^\d+\s+", "", parts[0])]


def place_name(address):
    """One label per place, so the same intersection written both ways is counted together.

    "UNIVERSITY AVE  &  ACTON ST" and "ACTON ST & UNIVERSITY AVE" -> "ACTON ST & UNIVERSITY AVE".
    Block addresses only get their spaces and street type cleaned up.

    Args:
        address (str): raw Block_Address value
    Returns:
        str or None: the label, None if missing
    """
    if not isinstance(address, str) or not address.strip():
        return None
    if "&" in address:
        return " & ".join(street_names(address))
    return clean_street(address)


def season(month):
    """Season of a month: winter (Dec-Feb), spring (Mar-May), summer (Jun-Aug), fall (Sep-Nov).

    Args:
        month (int): 1-12
    Returns:
        str: name of the season
    """
    if month < 1 or month > 12:
        raise ValueError(f"month should be 1-12, got {month}")
    if month in (12, 1, 2):
        return "winter"
    if month <= 5:
        return "spring"
    if month <= 8:
        return "summer"
    return "fall"
