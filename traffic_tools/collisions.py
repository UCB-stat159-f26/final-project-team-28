"""Helpers for the Berkeley collision data (notebooks/01_collisions.ipynb)."""

import re

import numpy as np
import pandas as pd

from .paths import DATA_RAW

COLLISION_FILE = "Collision_Data_(2011_to_Current)_-5081589139416405175.csv"

SEVERITY_ORDER = ["fatal", "serious", "minor", "possible", "unspecified", "none"]


def mercator_to_wgs84(x, y):
    """Convert Web Mercator (EPSG:3857) coordinates to WGS-84 lat/lon.

    Args:
        x, y: float or array, Web Mercator coordinates in metres
    Returns:
        (lat, lon) as float or array, in degrees
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    lon = x / 20037508.34 * 180.0
    lat = np.degrees(2.0 * np.arctan(np.exp(y / 20037508.34 * np.pi)) - np.pi / 2)
    return np.round(lat, 6), np.round(lon, 6)


def load_collisions(raw_dir=DATA_RAW):
    """Read the collision CSV and return a cleaned DataFrame.

    Rows without a year are dropped.  Web Mercator x/y are converted
    to WGS-84 lat/lon, and pcf_code / severity columns are derived.
    """
    df = pd.read_csv(f"{raw_dir}/{COLLISION_FILE}", low_memory=False)

    df = df.dropna(subset=["Year"])

    df["datetime"] = pd.to_datetime(
        df["Date"] + " " + df["Time"], format="%Y-%m-%d %H:%M:%S", errors="coerce"
    )
    df = df.rename(
        columns={
            "Year": "year",
            "Month": "month",
            "Hour": "hour",
            "Day of Week": "day_of_week",
            "Accident Location": "location",
            "PCF Description": "pcf_description",
            "PCF Category": "pcf_category",
            "Involved Objects": "involved_objects",
            "Party at Fault": "party_at_fault",
            "Injury Severity": "severity_raw",
            "Suspected Serious Injury": "serious_injuries",
            "Suspected Minor Injury": "minor_injuries",
            "Suspected Possible Injury": "possible_injuries",
        }
    )
    df["year"] = df["year"].astype(int)
    df["month"] = df["month"].astype(int)
    df["hour"] = df["hour"].astype(int)
    df["day_of_week"] = df["day_of_week"].astype(int)

    df["lat"], df["lon"] = mercator_to_wgs84(df["x"].values, df["y"].values)

    df["pcf_code"] = df["pcf_description"].map(pcf_code)
    df["severity"] = df["severity_raw"].map(severity_label)

    keep = [
        "datetime",
        "year",
        "month",
        "hour",
        "day_of_week",
        "location",
        "pcf_code",
        "pcf_description",
        "pcf_category",
        "involved_objects",
        "party_at_fault",
        "severity",
        "serious_injuries",
        "minor_injuries",
        "possible_injuries",
        "lat",
        "lon",
    ]
    return df[keep].reset_index(drop=True)


def pcf_code(description):
    """Extract the violation code from a PCF description string.

    "VC 22350: Unsafe speed ..." -> "VC 22350"
    "Unknown / Not Stated" -> None, "Other" -> None
    """
    if not isinstance(description, str):
        return None
    m = re.match(r"([A-Z]+ [\d.]+(?:\([a-z]\))?)", description)
    if m is None:
        return None
    return m.group(1)


CAUSE_GROUPS = {
    "speed": ["Speed Laws"],
    "turning / starting": ["Turning, Starting, Signaling"],
    "right of way": ["Right of Way"],
    "pedestrian": ["Pedestrians"],
    "signals / signs": ["Signs, Signals, Markings"],
    "DUI": ["Alcohol, DUI, Drug Offenses"],
    "passing / overtaking": ["Driving, Overtaking, Passing"],
}


def cause_group(pcf_category):
    """Map a PCF Category to a simplified cause group."""
    if pd.isna(pcf_category):
        return "other"
    for group, categories in CAUSE_GROUPS.items():
        if pcf_category in categories:
            return group
    return "other"


def severity_label(raw):
    """Normalise the Injury Severity string to a short label.

    "Suspected Serious Injury" -> "serious", "No Injury" -> "none", etc.
    """
    if pd.isna(raw):
        return "none"
    text = raw.lower()
    if "fatal" in text:
        return "fatal"
    if "serious" in text:
        return "serious"
    if "minor" in text:
        return "minor"
    if "possible" in text:
        return "possible"
    if "no injury" in text:
        return "none"
    return "unspecified"


def collision_mode(involved_objects):
    """Classify a collision by the vulnerable road user involved.

    Returns "pedestrian", "bicycle", or "vehicle".
    """
    if not isinstance(involved_objects, str):
        return "vehicle"
    text = involved_objects.lower()
    if "pedestrian" in text:
        return "pedestrian"
    if "bicycle" in text or "skateboard" in text or "scooter" in text:
        return "bicycle"
    return "vehicle"
