import glob
import numpy as np
import matplotlib.pyplot as plt
import sunpy.map
from skimage.measure import profile_line
import astropy.units as u
from astropy.coordinates import SkyCoord

# ==========================================
# 1. SETUP AND DATA LOADING
# ==========================================
fits_folder = r'D:\Dissertation\DATA\AIAL2\304\Flare time\*.fits'
file_list = sorted(glob.glob(fits_folder))

if not file_list:
    print("Error: No FITS files found. Check your path!")
    exit()

print(f"Loading {len(file_list)} files...")
maps = [sunpy.map.Map(f) for f in file_list]

# ==========================================
# 2. DEFINING THE ROI (CROPPING TO ACTIVE REGION)
# ==========================================
print("Cropping full-disk images to the Active Region...")

# Using the coordinates visible from your earlier dissertation figures
bottom_left = SkyCoord(-150 * u.arcsec, -550 * u.arcsec, frame=maps[0].coordinate_frame)
top_right = SkyCoord(250 * u.arcsec, -200 * u.arcsec, frame=maps[0].coordinate_frame)

# Crop every map in the list to this specific box
submaps = [m.submap(bottom_left, top_right=top_right) for m in maps]

# ==========================================
# 3. HANDLING SATURATED DATA (AEC CORRECTION)
# ==========================================
# Use the new 'submaps' instead of the full disk 'maps'
normalized_data = [m.data / m.exposure_time.to(u.s).value for m in submaps]

# Get the time of the first frame to calculate elapsed time for the X-axis
t0 = submaps[0].date
times_seconds = [(m.date - t0).to(u.s).value for m in submaps]

# Get the pixel scale (arcseconds per pixel) from the submap
pixel_scale = submaps[0].scale[0].value 

# ==========================================
# 4. DEFINING THE SLIT ON THE SOLAR SURFACE
# ==========================================
mid_idx = len(submaps) // 2
plt.figure(figsize=(8, 8))

# Plot the CROPPED image
plt.imshow(normalized_data[mid_idx], cmap='sdoaia304', origin='lower', vmin=0, vmax=np.percentile(normalized_data[mid_idx], 99.5))
plt.title("")
plt.xlabel("Solar X")
plt.ylabel("Solar Y")
print("\nWAITING FOR INPUT: Click two points on the image to define your slit.")

slit_coords = plt.ginput(2, timeout=0)
plt.close()

(x1, y1), (x2, y2) = slit_coords
print(f"Slit defined from ({x1:.1f}, {y1:.1f}) to ({x2:.1f}, {y2:.1f})")

# ==========================================
# 5. EXTRACTING THE TIME-DISTANCE ARRAY
# ==========================================
time_distance_array = []
for data in normalized_data:
    line_profile = profile_line(data, (y1, x1), (y2, x2), linewidth=3, mode='constant')
    time_distance_array.append(line_profile)

time_distance_array = np.array(time_distance_array).T

# ==========================================
# 6. CALCULATING EXPANSION VELOCITY
# ==========================================
plt.figure(figsize=(10, 6))
plt.imshow(time_distance_array, aspect='auto', origin='lower', cmap='afmhot', 
           extent=[times_seconds[0], times_seconds[-1], 0, time_distance_array.shape[0]])
plt.title("")
plt.xlabel("Time Elapsed (seconds)")
plt.ylabel("Distance Along Slit (pixels)")
print("\nWAITING FOR INPUT: Click the start and end of the bright diagonal streak.")

streak_coords = plt.ginput(2, timeout=0)
plt.close()

(t_start, d_start), (t_end, d_end) = streak_coords

delta_pixels = abs(d_end - d_start)
delta_time = abs(t_end - t_start)

distance_arcsec = delta_pixels * pixel_scale
distance_km = distance_arcsec * 725 
velocity = distance_km / delta_time

print("==========================================")
print(f"RESULTS FOR THIS CHANNEL:")
print(f"Distance Traveled: {distance_arcsec:.2f} arcsec ({distance_km:.2f} km)")
print(f"Time Elapsed: {delta_time:.2f} seconds")
print(f"--> EXPANSION VELOCITY: {velocity:.2f} km/s <--")
print("==========================================")