"""Reusable functions shared by the collision, stop, and calls-for-service notebooks.
"""

import numpy as np


def hello():
    return "Hello"


def to_grid(lat, lon, size=0.005):
    """Snap coordinates to the corner of a square grid cell.

    Used to put stops, collisions and calls on the same grid so they can
    be compared cell by cell. With the default size a cell is about
    550 m x 440 m in Berkeley. Stop data only has 3 decimals, so cells
    smaller than 0.001 don't make sense.

    Parameters
    ----------
    lat, lon : float or array-like
        Latitude and longitude in degrees.
    size : float
        Cell size in degrees.

    Returns
    -------
    tuple
        (lat, lon) of the south-west corner of the cell, rounded to 4
        decimals. Same shape as the inputs.
    """
    lat = np.floor(np.asarray(lat) / size + 1e-9) * size
    lon = np.floor(np.asarray(lon) / size + 1e-9) * size
    return np.round(lat, 4), np.round(lon, 4)
