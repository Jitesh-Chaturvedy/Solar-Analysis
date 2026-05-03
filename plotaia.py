import glob
import sunpy.map
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from scipy.ndimage import gaussian_filter1d


# =========================
# 📂 YOUR DATA FOLDER
# =========================
data_folder = r"D:\\Dissertation\\DATA\\AIAL2\\131"   # 🔁 CHANGE THIS

# =========================
# 📍 YOUR ROI (PIXEL COORDINATES)
# =========================
x_min, x_max = 1365, 3027
y_min, y_max = 778, 2209

# =========================
# 📥 LOAD FILES
# =========================
files = sorted(glob.glob(data_folder + "/*.fits"))

time_list = []
intensity_list = []

print(f"Total files found: {len(files)}")

# =========================
# 🔁 PROCESS EACH FILE
# =========================
for i, file in enumerate(files):
    try:
        print(f"[{i+1}/{len(files)}] Processing: {file}")

        m = sunpy.map.Map(file)

        # Extract ROI
        submap = m.data[y_min:y_max, x_min:x_max]

        # Remove saturated pixels
        data = submap.copy()
        data[data > 15000] = np.nan   # adjust if needed

        # Compute total intensity
        intensity = np.nansum(data)

        # Store time & intensity
        time_list.append(m.date.datetime)
        intensity_list.append(intensity)

    except Exception as e:
        print(f"Error in file {file}: {e}")

#SMOOTHING
intensity_smooth = gaussian_filter1d(intensity_list, sigma=2)
# Find peak index (use smoothed curve)
peak_index = np.argmax(intensity_smooth)
peak_time = time_list[peak_index]
peak_intensity = intensity_smooth[peak_index]
print("\n===== PEAK INFO =====")
print(f"Peak Time       : {peak_time.strftime('%H:%M:%S')}")
print(f"Peak Intensity  : {peak_intensity:.2e} DN/s")
#PLOT
plt.figure(figsize=(10,5))
# Raw curve
plt.plot(time_list, intensity_list, label="Raw", alpha=0.4)
# Smoothed curve
plt.plot(time_list, intensity_smooth, label="131ASmoothed", linewidth=2)
plt.scatter(peak_time, peak_intensity, color='red', zorder=5, s=30)
# 🔥 Clean peak info (top-right box)
plt.text(
    0.98, 0.95,
    f"Peak Time: {peak_time.strftime('%H:%M:%S')}\nPeak Intensity: {peak_intensity:.2e}",
    transform=plt.gca().transAxes,
    fontsize=10,
    verticalalignment='top',
    horizontalalignment='right',
    bbox=dict(facecolor='white', alpha=0.8, edgecolor='black'))
plt.xlabel("Time(UT)")
plt.ylabel("Intensity (DN/s)", fontsize=13)
plt.title("EUV Light Curve 131A(11:45-12:45 UT)")
# Time formatting
ax = plt.gca()
ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
ax.xaxis.set_major_locator(mdates.MinuteLocator(interval=5))
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()
plt.show()