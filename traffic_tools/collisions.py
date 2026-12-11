"""Helpers for the Berkeley collision data (notebooks/01_collisions.ipynb)."""

import re

import numpy as np
import pandas as pd

from .paths import DATA_RAW

COLLISION_FILE = "Collision_Data_(2011_to_Current)_-5081589139416405175.csv"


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
    to WGS-84 lat/lon.
    """
    df = pd.read_csv(f"{raw_dir}/{COLLISION_FILE}", low_memory=False)

    df = df.dropna(subset=["Year"])

    df["datetime"] = pd.to_datetime(df["Date"] + " " + df["Time"],
                                    format="%Y-%m-%d %H:%M:%S",
                                    errors="coerce")
    df = df.rename(columns={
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
    })
    df["year"] = df["year"].astype(int)
    df["month"] = df["month"].astype(int)
    df["hour"] = df["hour"].astype(int)
    df["day_of_week"] = df["day_of_week"].astype(int)

    df["lat"], df["lon"] = mercator_to_wgs84(df["x"].values, df["y"].values)

    keep = [
        "datetime", "year", "month", "hour", "day_of_week",
        "location", "pcf_description", "pcf_category",
        "involved_objects", "party_at_fault", "severity_raw",
        "serious_injuries", "minor_injuries", "possible_injuries",
        "lat", "lon",
    ]
    return df[keep].reset_index(drop=True)
