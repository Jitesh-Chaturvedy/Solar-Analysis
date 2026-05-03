import sunpy.map
import matplotlib.pyplot as plt

# 1. LOAD THE DATA
# Replace with your actual NB03 file path
inputFile = r"D:\Dissertation\DATA\SUIT\NB05\SUT_T24_1465_000582_Lev1.0_2024-10-03T12.18.11.977_0983NB05.fits"
amap = sunpy.map.Map(inputFile)

# 2. SET UP A CLEAN FIGURE
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Helvetica']

# Create a figure large enough to prevent text overlap
fig = plt.figure(figsize=(9, 7))

# Add a subplot that explicitly uses the SunPy map's coordinate projection
ax = fig.add_subplot(111, projection=amap)

# 3. PLOT THE IMAGE
# We use the 'inferno' colormap and bounds matching your raw data
im = amap.plot(axes=ax, cmap='plasma', vmin=100, vmax=60000)

# 4. AESTHETICS & FORMATTING
# Draw a subtle grid (without adding the clashing secondary labels)
ax.grid(alpha=0.3, color='white', linestyle='--')

# Set clean, professional labels
ax.set_xlabel('Solar-X (arcsec)', fontsize=12, fontweight='bold')
ax.set_ylabel('Solar-Y (arcsec)', fontsize=12, fontweight='bold')
ax.set_title(f"Aditya-L1 SUIT NB02 (280nm)\nFlare Ribbon Core - {amap.date.strftime('%Y-%m-%d %H:%M:%S')} UTC", 
             fontsize=14, pad=15, fontweight='bold')

# Add a clean colorbar
cbar = plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cbar.set_label('Intensity (DN/s)', fontsize=12, fontweight='bold')

plt.show()