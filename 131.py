import sunpy.map
import matplotlib.pyplot as plt
from astropy.coordinates import SkyCoord
import astropy.units as u
import numpy as np
import scipy.ndimage as ndimage
import astropy.units as u

# 1. Load your sequence of 5 AIA 94 Å FITS files (1 base + 4 time steps)
# (Update these to your actual 12-second cadence files)
paths = [
    r"D:\Dissertation\DATA\AIAL2\131\aia.lev1_euv_12s.2024-10-03T121820Z.131.image_lev1.fits", # Base image (t0)
    r"D:\Dissertation\DATA\AIAL2\131\aia.lev1_euv_12s.2024-10-03T121834Z.131.image_lev1.fits", # Step 1 (t1)
    r"D:\Dissertation\DATA\AIAL2\131\aia.lev1_euv_12s.2024-10-03T121844Z.131.image_lev1.fits", # Step 2 (t2)
    r"D:\Dissertation\DATA\AIAL2\131\aia.lev1_euv_12s.2024-10-03T121858Z.131.image_lev1.fits", # Step 3 (t3)
    r"D:\Dissertation\DATA\AIAL2\131\aia.lev1_euv_12s.2024-10-03T121908Z.131.image_lev1.fits"  # Step 4 (t4)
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
im = submaps[0].plot(axes=ax, cmap='sdoaia94', alpha=0.7)

# 4. Calculate differences and overlay contours
# We will use a warm-to-cool color palette to show time progression
time_colors = ['red', 'orange', 'yellow', 'cyan'] 

# Loop through the 4 time steps
for i in range(1, 5):
    diff_data = submaps[i].data - submaps[0].data
    
    smoothed_data = ndimage.gaussian_filter(diff_data, sigma=1.0) 
    
    robust_max = np.percentile(smoothed_data, 99.0)
    dynamic_level = robust_max * 0.25 
    
    # FIX: Create diff_map FIRST
    diff_map = sunpy.map.Map((smoothed_data, submaps[i].meta))
    
    # FIX: Now we can safely grab its unit!
    threshold = u.Quantity([dynamic_level], diff_map.unit) 
    
    diff_map.draw_contours(levels=threshold, axes=ax, colors=time_colors[i-1], linewidths=1.5)

# 5. Format axes
tx, ty = ax.coords
tx.set_format_unit('arcsec')
ty.set_format_unit('arcsec')
tx.set_axislabel('Solar-X (arcsec)')
ty.set_axislabel('Solar-Y (arcsec)')

plt.title("AIA 131 Å Plasma Expansion Tracking\n12:18:20 to 12:19:08 TAI")

# Create a custom legend so the reader knows what time each color represents
import matplotlib.lines as mlines
legend_lines = [mlines.Line2D([0], [0], color=c, lw=2, label=f'Step {j+1}') for j, c in enumerate(time_colors)]
ax.legend(handles=legend_lines, loc='upper right')

plt.show()