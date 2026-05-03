import sunpy.map
import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord
import astropy.units as u
import scipy.ndimage as ndimage
import numpy as np
from sklearn.cluster import KMeans
import matplotlib.lines as mlines

# ==============================
# 1. LOAD DATA
# ==============================
paths = [
    r"D:\Dissertation\DATA\AIAL2\1600\aia.lev1_uv_24s.2024-10-03T121816Z.1600.image_lev1.fits",
    r"D:\Dissertation\DATA\AIAL2\1600\aia.lev1_uv_24s.2024-10-03T121840Z.1600.image_lev1.fits",
    r"D:\Dissertation\DATA\AIAL2\1600\aia.lev1_uv_24s.2024-10-03T121904Z.1600.image_lev1.fits",
    r"D:\Dissertation\DATA\AIAL2\1600\aia.lev1_uv_24s.2024-10-03T121928Z.1600.image_lev1.fits",
    r"D:\Dissertation\DATA\AIAL2\1600\aia.lev1_uv_24s.2024-10-03T121952Z.1600.image_lev1.fits"
]

maps = [sunpy.map.Map(p) for p in paths]

# ==============================
# 2. ROI
# ==============================
bottom_left = SkyCoord(-150 * u.arcsec, -550 * u.arcsec, frame=maps[0].coordinate_frame)
top_right = SkyCoord(250 * u.arcsec, -200 * u.arcsec, frame=maps[0].coordinate_frame)

submaps = [m.submap(bottom_left, top_right=top_right) for m in maps]

# ==============================
# 3. INITIALIZE STORAGE
# ==============================
ribbon1_positions = []
ribbon2_positions = []

# ==============================
# 4. PLOT BASE IMAGE
# ==============================
fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection=submaps[0].wcs)
submaps[0].plot(axes=ax, cmap='sdoaia1600', alpha=0.8)

time_colors = ['red', 'orange', 'yellow', 'cyan']

# ==============================
# 5. PROCESS FRAMES
# ==============================
for i in range(1, len(submaps)):

    data = submaps[i].data

    # Smooth
    smoothed_data = ndimage.gaussian_filter(data, sigma=0.7)

    # Remove flare core to isolate ribbons
    core_cut = np.percentile(smoothed_data, 99.8)
    smoothed_data = np.where(smoothed_data < core_cut, smoothed_data, 0)

    # Threshold
    threshold_value = np.percentile(smoothed_data, 97)
    binary = smoothed_data > threshold_value

    # Region filtering (remove small noise artifacts)
    labeled, num_features = ndimage.label(binary)
    sizes = ndimage.sum(binary, labeled, range(1, num_features + 1))

    mask = np.zeros_like(binary)
    for j, size in enumerate(sizes):
        if size > 5:
            mask[labeled == (j + 1)] = 1

    filtered_data = np.where(mask, smoothed_data, 0)
    diff_map = sunpy.map.Map((filtered_data, submaps[i].meta))

    # ==========================
    # RIBBON CLUSTERING (Upgraded)
    # ==========================
    y, x = np.where(filtered_data > threshold_value)

    if len(x) < 10:
        continue

    points = np.column_stack((x, y))
    
    # UPGRADE: Get pixel intensities to use as weights
    pixel_weights = filtered_data[y, x]

    # UPGRADE: Intensity-weighted K-Means
    kmeans = KMeans(n_clusters=2, random_state=0)
    kmeans.fit(points, sample_weight=pixel_weights)
    centers = kmeans.cluster_centers_

    # Fix cluster flipping (sort by X position)
    if centers[0][0] < centers[1][0]:
        c1, c2 = centers[0], centers[1]
    else:
        c1, c2 = centers[1], centers[0]

    # Convert to solar coordinates
    p1 = diff_map.pixel_to_world(c1[0]*u.pix, c1[1]*u.pix)
    p2 = diff_map.pixel_to_world(c2[0]*u.pix, c2[1]*u.pix)

    ribbon1_positions.append(p1)
    ribbon2_positions.append(p2)

    # Draw contours
    threshold = u.Quantity([threshold_value], diff_map.unit)
    diff_map.draw_contours(levels=threshold,
                           axes=ax,
                           colors=time_colors[i-1],
                           linewidths=1.5)

# ==============================
# 6. FORMAT BASE IMAGE PLOT
# ==============================
tx, ty = ax.coords
tx.set_format_unit('arcsec')
ty.set_format_unit('arcsec')

tx.set_axislabel('Solar-X (arcsec)')
ty.set_axislabel('Solar-Y (arcsec)')
plt.title("AIA 1600 Å Flare Ribbon Tracking\n(24s Cadence)")

legend_lines = [mlines.Line2D([0], [0], color=c, lw=2, label=f'Step {i+1}') for i, c in enumerate(time_colors)]
ax.legend(handles=legend_lines, loc='upper right')

plt.show()

# ==============================
# 7. DISTANCE CALCULATION
# ==============================
distances = []
for p1, p2 in zip(ribbon1_positions, ribbon2_positions):
    dist = p1.separation(p2).to(u.arcsec)
    distances.append(dist.value)

distances = np.array(distances)

# ==============================
# 8. TIME ARRAY & SMOOTHING
# ==============================
times = np.arange(len(distances)) * 24  # 24s cadence
dist_smooth = ndimage.gaussian_filter(distances, sigma=0.5)

# ==============================
# 9. PLOT SEPARATION (Upgraded)
# ==============================
# UPGRADE: Dynamic error based on a conservative 2% distance uncertainty + 1.2 arcsec AIA resolution limit
error_bounds = (dist_smooth * 0.02) + 1.2 

plt.figure(figsize=(7, 5))
plt.errorbar(times, dist_smooth, yerr=error_bounds, fmt='o-', capsize=4, label='Separation')
plt.xlabel("Time (s)")
plt.ylabel("Ribbon Separation (arcsec)")
plt.title("Ribbon Separation vs Time")
plt.grid(True)
plt.legend()
plt.show()

# ==============================
# 10. VELOCITY & PHYSICAL UNITS
# ==============================
# UPGRADE: 725 km/arcsec is an approximation. 
# For exactness, sunpy's `spatial_scale` could be used, but 725 is fine for standard disk-center scaling.
dist_km = dist_smooth * 725 

plt.figure(figsize=(7, 5))
plt.plot(times, dist_km, marker='o', color='green')
plt.xlabel("Time (s)")
plt.ylabel("Separation (km)")
plt.title("Ribbon Separation (Physical Units)")
plt.grid(True)
plt.show()