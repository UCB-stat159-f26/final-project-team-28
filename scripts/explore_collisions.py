"""Quick sanity check on the collision data — not part of the final analysis."""

from traffic_tools.collisions import load_collisions, collision_mode, cause_group

df = load_collisions()
print(f"Rows: {len(df)}")
print(f"Year range: {df['year'].min()}-{df['year'].max()}")
print(f"Null lat: {df['lat'].isna().sum()}")
print()

df["mode"] = df["involved_objects"].map(collision_mode)
df["cause"] = df["pcf_category"].map(cause_group)

print("--- Severity ---")
print(df["severity"].value_counts())
print()

print("--- Mode ---")
print(df["mode"].value_counts())
print()

print("--- Cause ---")
print(df["cause"].value_counts())
print()

print("--- Lat/Lon sanity ---")
print(f"Lat: {df['lat'].min():.4f} to {df['lat'].max():.4f}")
print(f"Lon: {df['lon'].min():.4f} to {df['lon'].max():.4f}")
