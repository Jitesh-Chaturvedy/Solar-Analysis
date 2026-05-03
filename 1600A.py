import sunpy.map
import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord
import astropy.units as u
import scipy.ndimage as ndimage
import numpy as np
import glob
from scipy.signal import savgol_filter

# ==============================
# 1. LOAD ALL FILES
# ==============================
paths = sorted(glob.glob(
    r"D:\Dissertation\DATA\AIAL2\1600\*.fits"
))

print(f"Total files loaded: {len(paths)}")

maps = [sunpy.map.Map(p) for p in paths]

# ==============================
# 2. ROI
# ==============================
bottom_left = SkyCoord(-150 * u.arcsec, -550 * u.arcsec,
                       frame=maps[0].coordinate_frame)

top_right = SkyCoord(250 * u.arcsec, -200 * u.arcsec,
                     frame=maps[0].coordinate_frame)

submaps = [m.submap(bottom_left, top_right=top_right) for m in maps]

# ==============================
# 3. STORAGE
# ==============================
ribbon1_positions = []
ribbon2_positions = []
valid_times = []
distances = []

# ==============================
# 4. PROCESS FRAMES
# ==============================
for i in range(1, len(submaps)):

    data = submaps[i].data

    # Smooth
    smoothed_data = ndimage.gaussian_filter(data, sigma=0.7)

    # 🔥 Stronger core removal
    core_cut = np.percentile(smoothed_data, 99.5)
    smoothed_data = np.where(smoothed_data < core_cut, smoothed_data, 0)

    # Threshold
    threshold_value = np.percentile(smoothed_data, 97)

    binary = smoothed_data > threshold_value

    # Region filtering
    labeled, num_features = ndimage.label(binary)
    sizes = ndimage.sum(binary, labeled, range(1, num_features + 1))

    mask = np.zeros_like(binary)
    for j, size in enumerate(sizes):
        if size > 5:
            mask[labeled == (j + 1)] = 1

    filtered_data = np.where(mask, smoothed_data, 0)

    # ==========================
    # ROBUST RIBBON SPLITTING
    # ==========================
    y, x = np.where(filtered_data > threshold_value)

    if len(x) < 20:
        continue

    # Split left vs right
    x_mid = 120   # FIXED boundary

    left_mask = x < x_mid
    right_mask = x >= x_mid

    if np.sum(left_mask) < 10 or np.sum(right_mask) < 10:
        continue

    x1, y1 = np.mean(x[left_mask]), np.mean(y[left_mask])
    x2, y2 = np.mean(x[right_mask]), np.mean(y[right_mask])


    diff_map = sunpy.map.Map((filtered_data, submaps[i].meta))

    p1 = diff_map.pixel_to_world(x1 * u.pix, y1 * u.pix)
    p2 = diff_map.pixel_to_world(x2 * u.pix, y2 * u.pix)

    # Distance
    dist = p1.separation(p2).to(u.arcsec).value

    # 🔥 Reject unrealistic jumps
    if len(distances) > 0:
        if abs(dist - distances[-1]) > 20:
            continue

    distances.append(dist)
    ribbon1_positions.append(p1)
    ribbon2_positions.append(p2)

    # Time
    dt = (submaps[i].date - submaps[0].date).to(u.s).value
    valid_times.append(dt)

# Convert arrays
times = np.array(valid_times)
distances = np.array(distances)

# ==============================
# 5. SMOOTHING (SAFE)
# ==============================
window = 9 if len(distances) > 9 else len(distances) - 1
if window % 2 == 0:
    window -= 1

dist_smooth = savgol_filter(distances, window_length=window, polyorder=2)

# ==============================
# 6. PLOT SEPARATION
# ==============================
plt.figure()
plt.plot(times, distances, 'o--', label='Raw')
plt.plot(times, dist_smooth, '-', label='Smoothed')
plt.xlabel("Time (s)")
plt.ylabel("Ribbon Separation (arcsec)")
plt.title("Ribbon Separation vs Time")
plt.legend()
plt.grid()
plt.show()

# ==============================
# 7. VELOCITY
# ==============================
velocities = np.gradient(dist_smooth, times)
vel_kms = velocities * 725

plt.figure()
plt.plot(times, vel_kms, marker='o')
plt.xlabel("Time (s)")
plt.ylabel("Velocity (km/s)")
plt.title("Ribbon Expansion Velocity")
plt.grid()
plt.show()

# ==============================
# 8. PHYSICAL SEPARATION
# ==============================
dist_km = dist_smooth * 725

plt.figure()
plt.plot(times, dist_km, marker='o')
plt.xlabel("Time (s)")
plt.ylabel("Separation (km)")
plt.title("Ribbon Separation (Physical Units)")
plt.grid()
plt.show()