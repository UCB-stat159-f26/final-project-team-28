"""Helpers for the BPD stop data (notebooks/02_stops.ipynb)."""

import pandas as pd

from .paths import DATA_RAW

OLD_FILE = "RIPAData.csv"
NEW_FILE = "Berkeley_PD_Stop_Data_2024-Current.csv"

# the new file starts on 2024-01-01, but the old one runs until march 2024
CUTOFF = pd.Timestamp("2024-01-01")

COLUMNS = [
    "record_id", "person_num", "datetime", "duration", "stop_type",
    "lat", "lon", "city", "violation_type", "warning", "citation", "result",
]


def load_stops(raw_dir=DATA_RAW):
    """Read both BPD stop files and stack them into one table.

    The two files use different column names, so they are renamed to a
    shared set (see COLUMNS). Rows from the old RIPA file on or after
    2024-01-01 are dropped because the new file already has them.

    Parameters
    ----------
    raw_dir : str or pathlib.Path
        Folder holding the two raw csv files.

    Returns
    -------
    pandas.DataFrame
        One row per person stopped, with the columns in COLUMNS. Has
        ``datetime`` as a datetime column and a ``source`` column
        ("ripa" or "new") saying which file the row came from.
    """
    old = pd.read_csv(f"{raw_dir}/{OLD_FILE}", low_memory=False)
    new = pd.read_csv(f"{raw_dir}/{NEW_FILE}", low_memory=False)

    old = old.rename(columns={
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
    })
    old["datetime"] = pd.to_datetime(old["DateTimeOfStop"], format="%m/%d/%Y %H:%M")

    new = new.rename(columns={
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
    })
    new["datetime"] = pd.to_datetime(new["StopDate"] + " " + new["StopTime"],
                                     format="%m/%d/%Y %H:%M")
    # new file splits warnings into verbal / written, old file doesn't
    new["warning"] = new["VerbalWarningOffense"].fillna(new["WrittenWarningOffense"])
    new["stop_type"] = new["stop_type"].str.replace(" Stop", "").str.replace("Vehicular", "Vehicle")
    new["city"] = new["city"].str.title()

    old = old.loc[old["datetime"] < CUTOFF, COLUMNS]
    new = new.loc[new["datetime"] >= CUTOFF, COLUMNS]
    old["source"] = "ripa"
    new["source"] = "new"

    return pd.concat([old, new], ignore_index=True)


def violation_code(text):
    """Get the code section out of an offense description.

    BPD writes offenses like ``"VC 22450(A) FAIL STOP VEH:XWALK/ETC (I)"``.
    We only keep the code and section number, without the subsection,
    so ``"VC 22450"``. If there are several offenses separated by ``|``,
    only the first one is used.

    Parameters
    ----------
    text : str or None
        Offense text from the warning or citation column.

    Returns
    -------
    str or None
        Something like ``"VC 22450"`` or ``"VC 23123.5"``, or None if
        the text is missing or doesn't start with a code.
    """
    if not isinstance(text, str):
        return None
    first = text.split("|")[0].strip()
    parts = first.split(" ")
    if len(parts) < 2 or not parts[0].isalpha():
        return None
    section = parts[1].split("(")[0]
    if not section[:1].isdigit():
        return None
    return parts[0] + " " + section
