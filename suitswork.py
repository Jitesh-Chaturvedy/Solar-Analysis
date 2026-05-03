import matplotlib.pyplot as plt
import sunpy.map
from astropy.coordinates import SkyCoord
import astropy.units as u
from reproject import reproject_interp
import numpy as np

# ==========================================
# 1. LOAD YOUR MATCHED FILES
# ==========================================
# Use the ~12:18 UTC SUIT file and the ~12:25 UTC AIA 131 file (to avoid the diffraction spike)
aia_file = r"D:\Dissertation\DATA\AIAL2\131\aia.lev1_euv_12s.2024-10-03T121834Z.131.image_lev1.fits"
suit_file = r"D:\Dissertation\DATA\SUIT\NB01\SUT_T24_1465_000582_Lev1.0_2024-10-03T12.18.44.346_0983NB01.fits"

map_aia = sunpy.map.Map(aia_file)
map_suit = sunpy.map.Map(suit_file)

# ==========================================
# 2. THE REVERSE REPROJECTION
# ==========================================
print("Warping SDO/AIA loops into the SUIT ROI camera perspective...")

# This mathematically forces the AIA image to fit inside the 704x704 SUIT ROI WCS grid
aia_reprojected_array, footprint = reproject_interp(map_aia, map_suit.wcs, map_suit.data.shape)

# Create a new SunPy map with the warped AIA data, adopting the SUIT coordinate system
map_aia_aligned = sunpy.map.Map(aia_reprojected_array, map_suit.wcs)

# ==========================================
# 3. PLOT THE NEW SUIT-FOCUSED OVERLAY
# ==========================================
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica']

fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection=map_suit)

# Plot the SUIT NB01 ROI image as the base background
# We use a grayscale or 'magma' colormap so the ribbons pop nicely
map_suit.plot(axes=ax, cmap='magma') 

# Calculate dynamic contour levels for the AIA Loop-Tops
# We want to draw contours around the brightest 95%, 98%, and 99% of the SDO loops
aia_data_clean = np.nan_to_num(map_aia_aligned.data)
level_1 = np.percentile(aia_data_clean, 95.0)
level_2 = np.percentile(aia_data_clean, 98.0)
level_3 = np.percentile(aia_data_clean, 99.5)

# Draw the SDO hot loops as glowing CONTOURS over the SUIT camera feed
map_aia_aligned.draw_contours(
    axes=ax, 
    levels=[level_1, level_2, level_3],
    colors=['cyan', 'lime', 'white'], # Distinct colors to represent the hot coronal loops
    linewidths=2
)

ax.set_title("Aditya-L1 SUIT ROI:\nFlare Ribbons with SDO Coronal Loop Overlays", fontsize=14, pad=15)
ax.set_xlabel("Solar-X (arcsec)", fontsize=12)
ax.set_ylabel("Solar-Y (arcsec)", fontsize=12)

plt.show()