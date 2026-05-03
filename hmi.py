import sunpy.map
import matplotlib.pyplot as plt
import matplotlib.colors as colors
import astropy.units as u

# 1. Load your HMI FITS file
path = r"D:\Dissertation\DATA\HMI\hmi.M_45s.20241003_120000_TAI.2.magnetogram.fits"
hmi_map = sunpy.map.Map(path)

# 2. Create the subplot with WCS projection
fig = plt.figure(figsize=(8, 8))
ax = fig.add_subplot(111, projection=hmi_map.wcs)

# 3. Define the normalization
hmi_norm = colors.Normalize(vmin=-300, vmax=300)

# 4. Plot the map
im = hmi_map.plot(axes=ax, norm=hmi_norm, cmap='gray')

# --- THE NEW FIX: Overlaying Lat/Lon Lines ---
# This draws the Heliographic Stonyhurst grid (lat/lon in degrees) over the disk.
# Default spacing is 15 degrees. We use a subtle blue dashed line so it doesn't overpower the magnetogram.
hmi_map.draw_grid(axes=ax, color='blue', alpha=0.4, linestyle='--')

# Draw the solar limb to clearly define the edge of the sun
hmi_map.draw_limb(axes=ax, color='blue', linewidth=1.5)
# ---------------------------------------------

# 5. Manually force the axes to invert
ax.invert_xaxis()
ax.invert_yaxis()

# 6. Add colorbar
plt.colorbar(im, label='Magnetic Field (Gauss)', fraction=0.046, pad=0.04)

plt.savefig(r"D:\Dissertation\DATA\HMI\HMI_AR3842_Intro_Grid_BeforeFLare.png", dpi=300, bbox_inches='tight')
plt.show()