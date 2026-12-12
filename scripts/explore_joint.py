"""Quick check that the joint grid merge looks right."""

import pandas as pd
from scipy import stats

grid = pd.read_csv("data/processed/joint_grid.csv")
print(f"Grid cells: {len(grid)}")
print(f"Cells with all three > 0: {((grid['collisions'] > 0) & (grid['stops'] > 0) & (grid['calls'] > 0)).sum()}")
print()

for a, b in [("collisions", "stops"), ("collisions", "calls"), ("stops", "calls")]:
    r, p = stats.spearmanr(grid[a], grid[b])
    print(f"{a:12s} vs {b:12s}: r={r:.3f}")

print()
print("Top 5 cells by total events:")
grid["total"] = grid["collisions"] + grid["stops"] + grid["calls"]
print(grid.nlargest(5, "total")[["cell_lat", "cell_lon", "collisions", "stops", "calls"]].to_string())
