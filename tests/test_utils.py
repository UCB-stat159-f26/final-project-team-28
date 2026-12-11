import pytest

from traffic_tools.utils import to_grid


def test_to_grid():
    lat, lon = to_grid(37.8687, -122.2681)
    assert lat == pytest.approx(37.865)
    assert lon == pytest.approx(-122.27)


def test_to_grid_array():
    lat, lon = to_grid([37.87, 37.8749], [-122.27, -122.2651])
    assert list(lat) == [37.87, 37.87]
    assert list(lon) == [-122.27, -122.27]
