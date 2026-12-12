"""Reusable functions shared by the collision, stop, and calls-for-service notebooks."""

import numpy as np
import pandas as pd

from .paths import DATA_PROCESSED


def to_grid(lat, lon, size=0.005):
    """Snap lat/lon to the south-west corner of a grid cell.

    0.005 deg is about 550 x 440 m in Berkeley. Used for stops, collisions and calls.

    Args:
        lat (float or array): latitude in degrees
        lon (float or array): longitude in degrees
        size (float): cell size in degrees
    Returns:
        tuple: (cell_lat, cell_lon)
    """
    lat = np.floor(np.asarray(lat) / size + 1e-9) * size
    lon = np.floor(np.asarray(lon) / size + 1e-9) * size
    return np.round(lat, 4), np.round(lon, 4)


def mercator_to_latlon(x, y):
    """Convert Web Mercator x / y (EPSG:3857, in meters) to latitude / longitude in degrees.

    The collision file stores its points as Web Mercator x / y.

    Args:
        x (float or array): easting in meters
        y (float or array): northing in meters
    Returns:
        tuple: (lat, lon) in degrees
    """
    radius = 6378137.0  # the sphere Web Mercator uses
    lon = np.degrees(np.asarray(x, dtype=float) / radius)
    lat = np.degrees(
        2 * np.arctan(np.exp(np.asarray(y, dtype=float) / radius)) - np.pi / 2
    )
    return lat, lon


def load_joint_grid(years=None):
    """Load and merge grid-level counts for collisions, stops, and calls.

    Args:
        years: list of years to include. Default is 2021-2025 (the overlap period).
    Returns:
        DataFrame with cell_lat, cell_lon, collisions, stops, calls columns.
    """
    if years is None:
        years = list(range(2021, 2026))

    frames = {}
    for name, col in [
        ("collisions", "collisions"),
        ("stops", "stops"),
        ("calls", "calls"),
    ]:
        df = pd.read_csv(DATA_PROCESSED / f"{name}_by_cell_year.csv")
        df = df[df["year"].isin(years)]
        frames[col] = df.groupby(["cell_lat", "cell_lon"])[col].sum().reset_index()

    grid = frames["collisions"]
    for col in ["stops", "calls"]:
        grid = grid.merge(frames[col], on=["cell_lat", "cell_lon"], how="outer")
    return grid.fillna(0)
