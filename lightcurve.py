import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import sunpy.map
import astropy.units as u
from astropy.coordinates import SkyCoord

# ==========================================
# 0. GLOBAL AESTHETIC SETTINGS
# ==========================================
# Force Matplotlib to use a clean sans-serif font
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Helvetica', 'Arial', 'DejaVu Sans']
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['xtick.labelsize'] = 12
plt.rcParams['ytick.labelsize'] = 12
plt.rcParams['legend.fontsize'] = 11
plt.rcParams['grid.alpha'] = 0.3

# ==========================================
# 1. SETUP (Update these variables)
# ==========================================
# Point this directly to the folder containing your FITS files for the specific wavelength
folder_path = r'C:\SDO_AIA_Data\171A' 
wavelength = '171'
line_color = 'gold'

def crop_map(smap):
    """Crops the solar map to the specified Region of Interest."""
    bottom_left = SkyCoord(-150 * u.arcsec, -500 * u.arcsec, frame=smap.coordinate_frame)
    top_right = SkyCoord(250 * u.arcsec, -200 * u.arcsec, frame=smap.coordinate_frame)
    return smap.submap(bottom_left, top_right=top_right)

# ==========================================
# 2. DATA EXTRACTION & PROCESSING
# ==========================================
print(f"Processing files in {folder_path}...")
file_list = sorted(glob.glob(f"{folder_path}/*.fits"))

if not file_list:
    raise FileNotFoundError(f"No FITS files found in {folder_path}")

times = []
intensities = []

for f in file_list:
    try:
        smap = sunpy.map.Map(f)
        submap = crop_map(smap)
        exp_time = submap.exposure_time.to(u.s).value
        
        if exp_time > 0:
            # Clip negative values and normalize by exposure time
            corrected_data = np.clip(submap.data, 0, None) / exp_time
            total_intensity = np.sum(corrected_data)
            
            if total_intensity > 0:
                times.append(smap.date.datetime)
                intensities.append(total_intensity)
    except Exception as e:
        print(f"Error processing {f}: {e}")
        pass

if len(intensities) == 0:
    raise ValueError("No valid data could be extracted from the FITS files.")

# Create pandas series and apply rolling mean for smoothing
s = pd.Series(intensities, index=times).sort_index()
s_smooth = s.rolling(window=10, center=True).mean().dropna()

# ==========================================
# 3. PLOTTING
# ==========================================
fig, ax = plt.subplots(figsize=(10, 6))

# Plot Raw Data (faded) and Smoothed Data (solid)
ax.plot(s.index, s.values, color=line_color, alpha=0.25, linewidth=1, label=f'Raw {wavelength} $\\AA$')
ax.plot(s_smooth.index, s_smooth.values, color=line_color, linewidth=2.5, label='Smoothed')

# Find and mark the Peak
peak_time = s_smooth.idxmax()
peak_val = s_smooth.max()

# Plot the peak dot
ax.plot(peak_time, peak_val, marker='o', color=line_color, markersize=7)

# Annotate the peak time
ax.text(0.02, 0.90, f"Peak Time: {peak_time.strftime('%H:%M:%S')} UTC", 
        transform=ax.transAxes, color=line_color, fontsize=12, weight='bold')

# Formatting
ax.set_title(f"Light Curve of the October 3, 2024 X9.0 Flare ({wavelength} $\\AA$)", fontsize=16, pad=15)
ax.set_ylabel("Total Intensity (DN/s)", fontsize=14)
ax.set_xlabel("Time (UTC)", fontsize=14)

ax.legend(loc='upper right', framealpha=0.9)
ax.grid(True, linestyle='--')

# Format X-axis to show HH:MM
ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
plt.xticks(rotation=45)

plt.tight_layout()
plt.show()