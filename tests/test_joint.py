"""Tests for the joint analysis helper."""

import pandas as pd
import pytest

from traffic_tools.utils import load_joint_grid


def test_load_joint_grid_returns_dataframe():
    grid = load_joint_grid()
    assert isinstance(grid, pd.DataFrame)
    assert set(["cell_lat", "cell_lon", "collisions", "stops", "calls"]).issubset(grid.columns)


def test_load_joint_grid_no_nans():
    grid = load_joint_grid()
    assert grid.isna().sum().sum() == 0


def test_load_joint_grid_subset_years():
    grid_all = load_joint_grid()
    grid_one = load_joint_grid(years=[2023])
    assert len(grid_one) <= len(grid_all)
    assert grid_one["collisions"].sum() <= grid_all["collisions"].sum()
