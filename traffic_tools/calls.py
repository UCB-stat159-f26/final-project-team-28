"""Helpers for the BPD calls for service data (notebooks/03_calls_for_service.ipynb)."""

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
    calls = raw.rename(columns={
        "Incident_Number": "incident",
        "Call_Type": "call_type",
        "Source": "source",
        "Progress": "progress",
        "Priority": "priority",
        "Dispositions": "disposition",
        "Block_Address": "address",
        "ZIP_Code": "zip",
    })
    utc = pd.to_datetime(calls["CreateDatetime"], format="%Y/%m/%d %H:%M:%S+00", utc=True)
    calls["datetime"] = utc.dt.tz_convert(LOCAL_TZ).dt.tz_localize(None)
    calls = calls[calls["datetime"].notna()]
    cols = ["incident", "datetime", "call_type", "source", "progress",
            "priority", "disposition", "address", "zip"]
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
