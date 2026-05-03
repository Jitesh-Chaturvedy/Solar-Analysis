import glob
import sunpy.map
import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter1d
import matplotlib.dates as mdates

# =========================
# 📂 DATA FOLDER
# =========================
data_folder = r"D:\Dissertation\DATA\AIAL2\94"

files = sorted(glob.glob(data_folder + "/*.fits"))

# =========================
# 📍 ROI (YOUR VALUES)
# =========================
x_min, x_max = 1365, 3027
y_min, y_max = 778, 2209

# =========================
# 🎯 BETTER REGION SPLIT
# =========================
width = x_max - x_min
x_center = (x_min + x_max) // 2

# Make core narrower (1/5 of ROI width)
core_half_width = width // 10

x2 = int(x_center - core_half_width)
x3 = int(x_center + core_half_width)

# Regions:
# Left  = x_min → x2
# Core  = x2 → x3
# Right = x3 → x_max

# =========================
# 📦 STORAGE
# =========================
time_list = []
I_left, I_core, I_right = [], [], []

print(f"Processing {len(files)} files...")

# =========================
# 🔁 MAIN LOOP
# =========================
for file in files:
    try:
        m = sunpy.map.Map(file)
        data = m.data

        # Extract regions
        r_left  = data[y_min:y_max, x_min:x2].copy()
        r_core  = data[y_min:y_max, x2:x3].copy()
        r_right = data[y_min:y_max, x3:x_max].copy()

        # Remove saturation
        r_left[r_left > 15000] = np.nan
        r_core[r_core > 15000] = np.nan
        r_right[r_right > 15000] = np.nan

        # Sum intensity
        I_left.append(np.nansum(r_left))
        I_core.append(np.nansum(r_core))
        I_right.append(np.nansum(r_right))

        time_list.append(m.date.datetime)

    except Exception as e:
        print(f"Error: {e}")

# Take pre-flare baseline (first ~20 points)
baseline_left  = np.mean(I_left[:20])
baseline_core  = np.mean(I_core[:20])
baseline_right = np.mean(I_right[:20])

# Subtract background
I_left  = I_left  - baseline_left
I_core  = I_core  - baseline_core
I_right = I_right - baseline_right
I_left[I_left < 0] = 0
I_core[I_core < 0] = 0
I_right[I_right < 0] = 0
# =========================
# 🔧 SMOOTHING
# =========================
I_left  = gaussian_filter1d(I_left, sigma=2)
I_core  = gaussian_filter1d(I_core, sigma=2)
I_right = gaussian_filter1d(I_right, sigma=2)

# =========================
# 🔥 NORMALIZATION (KEY FIX)
# =========================

# =========================
# 📈 PLOTTING (CLEAN STYLE)
# =========================
plt.figure(figsize=(10,5))

plt.plot(time_list, I_left,  label="Left Loops", linewidth=2)
plt.plot(time_list, I_core,  label="Core", linewidth=2)
plt.plot(time_list, I_right, label="Right Loops", linewidth=2)

plt.xlabel("Time (UT)", fontsize=12)
plt.ylabel("Normalized Intensity", fontsize=12)
plt.title("Multi-Region EUV Light Curve (94 Å)", fontsize=13)

# Time formatting
ax = plt.gca()
ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
ax.xaxis.set_major_locator(mdates.MinuteLocator(interval=5))

plt.xticks(rotation=45)

# Clean grid
plt.grid(alpha=0.3)

# Legend
plt.legend()

plt.tight_layout()
plt.show()