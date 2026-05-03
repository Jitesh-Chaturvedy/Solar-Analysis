import sunpy.map
import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord
import astropy.units as u
import scipy.ndimage as ndimage
import astropy.units as u

# 1. Load your sequence of 5 AIA 94 Å FITS files (1 base + 4 time steps)
# (Update these to your actual 12-second cadence files)
paths = [
    r"D:\Dissertation\DATA\AIAL2\304\aia.lev1_euv_12s.2024-10-03T121819Z.304.image_lev1.fits", # Base image (t0)
    r"D:\Dissertation\DATA\AIAL2\304\aia.lev1_euv_12s.2024-10-03T121833Z.304.image_lev1.fits", # Step 1 (t1)
    r"D:\Dissertation\DATA\AIAL2\304\aia.lev1_euv_12s.2024-10-03T121843Z.304.image_lev1.fits", # Step 2 (t2)
    r"D:\Dissertation\DATA\AIAL2\304\aia.lev1_euv_12s.2024-10-03T121857Z.304.image_lev1.fits", # Step 3 (t3)
    r"D:\Dissertation\DATA\AIAL2\304\aia.lev1_euv_12s.2024-10-03T121907Z.304.image_lev1.fits"  # Step 4 (t4)
]

# Load all maps into a list
maps = [sunpy.map.Map(p) for p in paths]

# 2. Define the bounding box for your Active Region crop
bottom_left = SkyCoord(-150 * u.arcsec, -550 * u.arcsec, frame=maps[0].coordinate_frame)
top_right = SkyCoord(250 * u.arcsec, -200 * u.arcsec, frame=maps[0].coordinate_frame)

# Crop all maps in the list
submaps = [m.submap(bottom_left, top_right=top_right) for m in maps]

# 3. Set up the main plot using the Base Image (t0)
fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection=submaps[0].wcs)

# Plot the base image. Using the default 94A colormap, but slightly faded (alpha=0.7)
im = submaps[0].plot(axes=ax, cmap='sdoaia304', alpha=0.7)

# 4. Calculate differences and overlay contours
# We will use a warm-to-cool color palette to show time progression
time_colors = ['red', 'orange', 'yellow', 'cyan'] 

# Loop through the 4 time steps
import numpy as np

for i in range(1, 5):

    diff_data = submaps[i].data - submaps[i-1].data

    smoothed_data = ndimage.gaussian_filter(diff_data, sigma=1)
    core_threshold = np.percentile(smoothed_data, 99.9)
    core_mask = smoothed_data < core_threshold

    smoothed_data = smoothed_data * core_mask
    # Compute threshold FIRST
    threshold_value = np.percentile(smoothed_data, 97.8)

    # Binary mask
    binary = smoothed_data > threshold_value

    # Label regions
    labeled, num_features = ndimage.label(binary)
    sizes = ndimage.sum(binary, labeled, range(1, num_features + 1))

    mask = np.zeros_like(binary)

    for j, size in enumerate(sizes):
        if size > 40:
            mask[labeled == (j + 1)] = 1

    # Apply mask
    filtered_data = np.where(mask, smoothed_data, 0)
    # Recompute threshold on filtered data (more stable)
    if np.any(filtered_data > 0):
        threshold_value = np.percentile(filtered_data[filtered_data > 0], 90)
    else:
        continue

    diff_map = sunpy.map.Map((filtered_data, submaps[i].meta))

    threshold = u.Quantity([threshold_value], diff_map.unit)

    diff_map.draw_contours(levels=threshold,
                           axes=ax,
                           colors=time_colors[i-1],
                           linewidths=1.5)
# 5. Format axes
tx, ty = ax.coords
tx.set_format_unit('arcsec')
ty.set_format_unit('arcsec')
tx.set_axislabel('Solar-X (arcsec)')
ty.set_axislabel('Solar-Y (arcsec)')

plt.title("AIA 304 Å Plasma Expansion Tracking\n12:18:25 to 12:19:13 TAI")
# Create a custom legend so the reader knows what time each color represents
import matplotlib.lines as mlines
legend_lines = [mlines.Line2D([0], [0], color=c, lw=2, label=f'Step {j+1}') for j, c in enumerate(time_colors)]
ax.legend(handles=legend_lines, loc='upper right')

# 1. Force the plot to draw on the screen so you can interact with it
plt.draw()
plt.pause(0.1) 

print("--- INTERACTIVE MODE PAUSED ---")
print("1. Use the magnifying glass tool to zoom in on the lower-right ribbon.")
print("2. IMPORTANT: Click the magnifying glass icon AGAIN to turn it off once zoomed.")
# This line halts the Python script until you literally press Enter in the terminal
input("3. Press ENTER in this terminal when you are ready to click your points...")

print("\n--- CLICKING LIVE ---")
print("Click exactly TWO points on the plot:")
print("Point 1: The starting Red contour.")
print("Point 2: The ending Cyan contour.")

# Start listening for the two measurement clicks
clicks = plt.ginput(2, timeout=-1)

# Extract the raw PIXEL coordinates from the click
px_start_x, px_start_y = clicks[0]
px_end_x, px_end_y = clicks[1]

# THE FIX: Use SunPy's WCS to convert pixels directly to physical solar coordinates!
point_1 = diff_map.pixel_to_world(px_start_x * u.pix, px_start_y * u.pix)
point_2 = diff_map.pixel_to_world(px_end_x * u.pix, px_end_y * u.pix)

# Now calculate the true spherical distance
distance_arcsec = point_1.separation(point_2).to(u.arcsec)
distance_km = distance_arcsec.value * 725 * u.km

time_delta = 34.0 * u.s
velocity = distance_km / time_delta

print("\n" + "-" * 30)
# Notice we are printing the true World Coordinates now, not the pixels
print(f"Precise Start: ({point_1.Tx.value:.2f}\", {point_1.Ty.value:.2f}\")")
print(f"Precise End:   ({point_2.Tx.value:.2f}\", {point_2.Ty.value:.2f}\")")
print(f"Distance:      {distance_arcsec:.2f}  ({distance_km:.2f})")
print(f"Time Delta:    {time_delta}")
print(f"EXPANSION VELOCITY: {velocity.to(u.km/u.s):.2f}")
print("-" * 30)

plt.draw()
plt.show(block=True)