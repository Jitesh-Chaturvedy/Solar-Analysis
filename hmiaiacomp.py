import sunpy.map
import matplotlib.pyplot as plt
import scipy.ndimage as ndimage
import astropy.units as u
from astropy.coordinates import SkyCoord
import matplotlib.colors as colors
hmi_path = r"D:\Dissertation\DATA\HMI\hmi.M_45s.20241003_121930_TAI.2.magnetogram.fits"
# 1. Load HMI and instantly ROTATE it so North is Up (This fixes the backward axis!)
hmi_raw = sunpy.map.Map(hmi_path)
hmi_map = hmi_raw.rotate()  

aia_base_path = r"D:\Dissertation\DATA\AIAL2\304\aia.lev1_euv_12s.2024-10-03T121819Z.304.image_lev1.fits", # Base image (t0) 
aia_step4_path = r"D:\Dissertation\DATA\AIAL2\304\aia.lev1_euv_12s.2024-10-03T121907Z.304.image_lev1.fits"  # Step 4 (t4) 
# 2. Load your AIA maps
aia_map_0 = sunpy.map.Map(aia_base_path)
aia_map_4 = sunpy.map.Map(aia_step4_path)

# 3. Define the bounding box
bottom_left = SkyCoord(-150 * u.arcsec, -550 * u.arcsec, frame=hmi_map.coordinate_frame)
top_right = SkyCoord(250 * u.arcsec, -200 * u.arcsec, frame=hmi_map.coordinate_frame)

# Crop all three maps
hmi_submap = hmi_map.submap(bottom_left, top_right=top_right)
aia_sub0 = aia_map_0.submap(bottom_left, top_right=top_right)
aia_sub4 = aia_map_4.submap(bottom_left, top_right=top_right)

# 4. Generate 304 Å Difference Data (with the 1-pixel rounding fix)
min_y = min(aia_sub0.data.shape[0], aia_sub4.data.shape[0])
min_x = min(aia_sub0.data.shape[1], aia_sub4.data.shape[1])

data_0_trimmed = aia_sub0.data[:min_y, :min_x]
data_4_trimmed = aia_sub4.data[:min_y, :min_x]

diff_data = data_4_trimmed - data_0_trimmed
smoothed_data = ndimage.gaussian_filter(diff_data, sigma=0.5)

# Use aia_sub4.meta so the WCS data remains attached to the difference map
diff_map = sunpy.map.Map((smoothed_data, aia_sub4.meta))

# 5. Plotting
fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection=hmi_submap.wcs)

# Grayscale normalization
hmi_norm = colors.Normalize(vmin=-1000, vmax=1000)
hmi_submap.plot(axes=ax, cmap='gray', norm=hmi_norm)

# Overlay the contour
threshold = u.Quantity([200], diff_map.unit) 
diff_map.draw_contours(levels=threshold, axes=ax, colors='cyan', linewidths=2)

plt.colorbar(label='Magnetic Field (Gauss)', fraction=0.046, pad=0.04)
plt.title(f"Corrected HMI Magnetic Topology Overlay\n{hmi_submap.date.isot}")

plt.show()