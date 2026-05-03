import sunpy.map
import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord
import astropy.units as u
import scipy.ndimage as ndimage
import numpy as np
import matplotlib.lines as mlines

# ==============================
# 1. LOAD DATA
# ==============================
paths = [
    r"D:\Dissertation\DATA\AIAL2\94\aia.lev1_euv_12s.2024-10-03T121825Z.94.image_lev1.fits",
    r"D:\Dissertation\DATA\AIAL2\94\aia.lev1_euv_12s.2024-10-03T121839Z.94.image_lev1.fits",
    r"D:\Dissertation\DATA\AIAL2\94\aia.lev1_euv_12s.2024-10-03T121849Z.94.image_lev1.fits",
    r"D:\Dissertation\DATA\AIAL2\94\aia.lev1_euv_12s.2024-10-03T121903Z.94.image_lev1.fits",
    r"D:\Dissertation\DATA\AIAL2\94\aia.lev1_euv_12s.2024-10-03T121913Z.94.image_lev1.fits"
]

maps = [sunpy.map.Map(p) for p in paths]

# ==============================
# 2. ROI
# ==============================
bottom_left = SkyCoord(-150 * u.arcsec, -550 * u.arcsec, frame=maps[0].coordinate_frame)
top_right = SkyCoord(250 * u.arcsec, -200 * u.arcsec, frame=maps[0].coordinate_frame)

submaps = [m.submap(bottom_left, top_right=top_right) for m in maps]

# ==============================
# 3. STORAGE
# ==============================
loop_positions = []

# ==============================
# 4. PLOT BASE IMAGE
# ==============================
fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection=submaps[0].wcs)
submaps[0].plot(axes=ax, cmap='sdoaia94', alpha=0.8)

time_colors = ['red', 'orange', 'yellow', 'cyan']

# ==============================
# 5. PROCESS FRAMES
# ==============================
for i in range(1, len(submaps)):

    data = submaps[i].data

    # Smooth
    smoothed_data = ndimage.gaussian_filter(data, sigma=1.0)

    # Keep only hottest structures (loop-top)
    threshold_value = np.percentile(smoothed_data, 99)

    binary = smoothed_data > threshold_value

    y, x = np.where(binary)

    if len(x) < 10:
        continue

    # ✅ SINGLE centroid (loop-top)
    x_c = np.mean(x)
    y_c = np.mean(y)

    diff_map = sunpy.map.Map((smoothed_data, submaps[i].meta))

    point = diff_map.pixel_to_world(x_c * u.pix, y_c * u.pix)

    loop_positions.append(point)

    # Plot marker
    ax.plot_coord(point, 'o', color=time_colors[i-1], markersize=6)

# ==============================
# 6. FORMAT IMAGE
# ==============================
tx, ty = ax.coords
tx.set_format_unit('arcsec')
ty.set_format_unit('arcsec')

tx.set_axislabel('Solar-X (arcsec)')
ty.set_axislabel('Solar-Y (arcsec)')
plt.title("AIA 94 Å Loop-top Tracking")

legend_lines = [mlines.Line2D([0], [0], color=c, marker='o', lw=0, label=f'Step {i+1}')
                for i, c in enumerate(time_colors)]
ax.legend(handles=legend_lines)

plt.show()

# ==============================
# 7. HEIGHT TRACKING
# ==============================
heights = []

for p in loop_positions:
    heights.append(p.Ty.value)  # Y = height

heights = np.array(heights)

times = np.arange(len(heights)) * 12

# ==============================
# 8. HEIGHT PLOT
# ==============================
plt.figure()
plt.plot(times, heights, marker='o')
plt.xlabel("Time (s)")
plt.ylabel("Loop-top Height (arcsec)")
plt.title("Loop-top Height vs Time (94 Å)")
plt.grid()
plt.show()

# ==============================
# 9. VELOCITY
# ==============================
velocities = np.gradient(heights, times)
vel_kms = velocities * 725

plt.figure()
plt.plot(times, vel_kms, marker='o')
plt.xlabel("Time (s)")
plt.ylabel("Velocity (km/s)")
plt.title("Loop-top Velocity (94 Å)")
plt.grid()
plt.show()