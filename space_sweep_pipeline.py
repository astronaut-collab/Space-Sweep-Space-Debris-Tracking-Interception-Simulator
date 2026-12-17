# !pip install skyfield spacetrack numpy matplotlib
# 🚀 Imports
from spacetrack import SpaceTrackClient
from skyfield.api import load, EarthSatellite, wgs84
from datetime import datetime
from math import sqrt, pi
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np
import getpass
import os
# 🔐 1) Log in to Space‑Track
# Space-Track login: register a free account at https://www.space-track.org/
# and export these two variables before running (or paste your values in here).
st = SpaceTrackClient(
    identity=os.environ.get("SPACE_TRACK_USER", ""),
    password=os.environ.get("SPACE_TRACK_PASS", ""),
)
# ⚙️ 2) Fetch a manageable batch of TLEs (as dicts)
BATCH_SIZE = 500
print(f"Fetching {BATCH_SIZE} latest catalog objects…")
tle_records = list(st.tle_latest(limit=BATCH_SIZE))
print(f" ↳ Retrieved {len(tle_records)} records.\n")
# 🏷️ 3) Parse + filter for debris entries (name contains 'DEB')
tle_data = []
for rec in tle_records:
    # keys may be 'OBJECT_NAME', 'TLE_LINE1', 'TLE_LINE2'
    name = rec.get('OBJECT_NAME') or rec.get('NAME') or rec.get('name')
    l1 = rec.get('TLE_LINE1') or rec.get('line1')
    l2 = rec.get('TLE_LINE2') or rec.get('line2')
    if name and l1 and l2 and 'DEB' in name.upper():
        tle_data.append((name, l1, l2))

print(f"  ↳ Filtered to {len(tle_data)} debris entries.\n")
# 🔧 4) Build Skyfield Satellite objects
ts = load.timescale()
satellites, names = [], []
for name, l1, l2 in tle_data:
    try:
        sat = EarthSatellite(l1, l2, name, ts)
        satellites.append(sat)
        names.append(name)
    except Exception:
        continue
print(f"Built {len(satellites)} Skyfield satellite objects.\n")
# 🌍 5) Filter to true LEO (< 2000 km)
t = ts.now()
R_EARTH = 6371.0
leo_sats, leo_names = [], []
for sat, nm in zip(satellites, names):
    alt = np.linalg.norm(sat.at(t).position.km) - R_EARTH
    if alt < 2000.0:
        leo_sats.append(sat)
        leo_names.append(nm)

print(f"Filtered to {len(leo_sats)} LEO debris objects.\n")
if not leo_sats:
    raise RuntimeError("Still no LEO debris! Try increasing BATCH_SIZE or credentials.")
  # ⚠️ 6) Collision risk detection (< 10 km)
threshold_km = 10.0
risks = []
for i in range(len(leo_sats)):
    for j in range(i+1, len(leo_sats)):
        d = np.linalg.norm(
            leo_sats[i].at(t).position.km - leo_sats[j].at(t).position.km
        )
        if d < threshold_km:
            risks.append((leo_names[i], leo_names[j], d))

if risks:
    print("🚨 Potential collisions:")
    for a, b, d in risks[:5]:
        print(f"  • {a} ↔ {b} | sep = {d:.2f} km")
    print(f"  …and {len(risks)-5} more\n")
else:
    print("✅ No close‑approach pairs found.\n")
  # 🎯 7) Select target for chaser
if risks:
    target_name = risks[0][0]
    idx = leo_names.index(target_name)
    target_sat = leo_sats[idx]
    print(f"Targeting high‑risk debris: {target_name}\n")
else:
    target_sat = leo_sats[0]
    target_name = leo_names[0]
    print(f"No imminent risk; targeting first LEO debris: {target_name}\n")
  # 🔭 8) Compute radii & Δv
pos_t = target_sat.at(t).position.km
r_t = np.linalg.norm(pos_t)
r_c = R_EARTH + 700.0  # chaser at 700 km

mu = 398600.0
v_c = np.sqrt(mu / r_c)
v_t = np.sqrt(mu / r_t)
v_tr1 = np.sqrt(2 * mu * r_t / (r_c * (r_c + r_t)))
v_tr2 = np.sqrt(2 * mu * r_c / (r_t * (r_c + r_t)))

dv1 = abs(v_tr1 - v_c)
dv2 = abs(v_t    - v_tr2)
print(f"Chaser radius: {r_c:.2f} km")
print(f"Target  radius: {r_t:.2f} km")
print(f"Δv₁: {dv1:.3f} km/s   Δv₂: {dv2:.3f} km/s   Total Δv: {dv1+dv2:.3f} km/s\n")
# ⚠️ 7) Collision detection function
def check_collision_risks(chaser_pos, satellites, times, threshold_km=10):
    alerts = []
    for i, time in enumerate(times):
        cx, cy, cz = chaser_pos[:, i]
        for j, sat in enumerate(satellites):
            sx, sy, sz = sat.at(time).position.km
            distance = sqrt((sx - cx)**2 + (sy - cy)**2 + (sz - cz)**2)
            if distance < threshold_km:
                alerts.append((time.utc_strftime('%H:%M:%S'), names[j], round(distance, 2)))
    return alerts
from skyfield.api import load
from datetime import datetime
import numpy as np
from math import pi

# Time setup
ts = load.timescale()
now = datetime.utcnow()
times = ts.utc(now.year, now.month, now.day, range(0, 60, 2))

# Chaser orbit simulation
def simulate_chaser_orbit(alt_km, times):
    r = alt_km + 6371
    theta = np.linspace(0, 2 * pi, len(times))
    x = r * np.cos(theta)
    y = r * np.sin(theta)
    z = np.zeros_like(theta)
    return np.array([x, y, z])

chaser_alt = 550  # km
chaser_xyz = simulate_chaser_orbit(chaser_alt, times)
# 🎨 Clean 3D Visualization (with better chaser highlighting)
fig = plt.figure(figsize=(12, 10))
ax = fig.add_subplot(111, projection='3d')
ax.set_title("LEO Debris and Chaser Orbit Visualization", fontsize=14)

# Plot only the first 10 debris for clarity
max_debris = 10
for idx, sat in enumerate(satellites[:max_debris]):
    pos = sat.at(times).position.km
    ax.plot(pos[0], pos[1], pos[2], label=names[idx])

# Plot the chaser satellite
ax.plot(chaser_xyz[0], chaser_xyz[1], chaser_xyz[2], 'r--', linewidth=2.5, label='Chaser Satellite')

# Highlight the initial position of the chaser
ax.scatter(chaser_xyz[0][0], chaser_xyz[1][0], chaser_xyz[2][0], color='red', s=50, label='Chaser Start')

# Add axis labels
ax.set_xlabel("X (km)")
ax.set_ylabel("Y (km)")
ax.set_zlabel("Z (km)")

# Set equal scale for better realism
max_range = max(
    np.ptp(chaser_xyz[0]), np.ptp(chaser_xyz[1]), np.ptp(chaser_xyz[2])
)
ax.set_box_aspect([1, 1, 1])  # Equal aspect ratio

# Show concise legend
ax.legend(loc='upper right', fontsize=8)
plt.tight_layout()
plt.show()
r_chaser = 6371 + chaser_alt  # km
v_chaser = sqrt(398600 / r_chaser)  # circular velocity
T_chaser = 2 * pi * r_chaser / v_chaser / 60  # period in minutes

print(f"🛰️ Chaser Orbit Info:")
print(f"- Altitude: {chaser_alt} km")
print(f"- Radius from Earth center: {r_chaser:.2f} km")
print(f"- Orbital velocity: {v_chaser:.2f} km/s")
print(f"- Orbital period: {T_chaser:.2f} minutes")

