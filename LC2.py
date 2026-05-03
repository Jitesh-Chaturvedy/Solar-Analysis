import glob
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import sunpy.map
import astropy.units as u
from astropy.coordinates import SkyCoord

# ==========================================
# 0. GLOBAL AESTHETIC SETTINGS (Thesis Mode)
# ==========================================
# ==========================================
# 0. GLOBAL AESTHETIC SETTINGS (Minimalist Mode)
# ==========================================
# Force Matplotlib to use a clean sans-serif font
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Helvetica', 'Arial', 'DejaVu Sans']
plt.rcParams['axes.labelsize'] = 14
plt.rcParams['xtick.labelsize'] = 12
plt.rcParams['ytick.labelsize'] = 12
plt.rcParams['legend.fontsize'] = 11
# Make the grid lines even more subtle
plt.rcParams['grid.alpha'] = 0.3

# ==========================================
# 1. SETUP
# ==========================================
channels = ['131', '94', '193', '171', '304']
color_map = {
    '131': 'teal', '94': 'darkgreen', '193': 'sienna', 
    '171': 'gold', '304': 'red'
}
base_path = r'D:\Dissertation\DATA\AIAL2'

def crop_map(smap):
    bottom_left = SkyCoord(-150 * u.arcsec, -500 * u.arcsec, frame=smap.coordinate_frame)
    top_right = SkyCoord(250 * u.arcsec, -200 * u.arcsec, frame=smap.coordinate_frame)
    return smap.submap(bottom_left, top_right=top_right)

# ==========================================
# 2. CREATE THE STACKED SUBPLOTS
# ==========================================
fig, axes = plt.subplots(nrows=len(channels), ncols=1, figsize=(12, 14), sharex=True)

for i, chan in enumerate(channels):
    ax = axes[i]
    print(f"Processing channel {chan} Å...")
    
    file_list = sorted(glob.glob(f"{base_path}/{chan}/*.fits"))
    if not file_list:
        ax.text(0.5, 0.5, f"No data for {chan} A", ha='center')
        continue

    times = []
    intensities = []

    for f in file_list:
        try:
            smap = sunpy.map.Map(f)
            submap = crop_map(smap)
            exp_time = submap.exposure_time.to(u.s).value
            
            if exp_time > 0:
                corrected_data = np.clip(submap.data, 0, None) / exp_time
                total_intensity = np.sum(corrected_data)
                
                if total_intensity > 0:
                    times.append(smap.date.datetime)
                    intensities.append(total_intensity)
        except Exception as e:
            pass

    if len(intensities) > 0:
        s = pd.Series(intensities, index=times).sort_index()
        s_smooth = s.rolling(window=10, center=True).mean().dropna()

        # ------------------------------------------
        # 3. PLOT RAW, SMOOTHED, AND ANNOTATE PEAK
        # ------------------------------------------
        # Plot Raw Data (faded) and Smoothed Data (solid)
        ax.plot(s.index, s.values, color=color_map[chan], alpha=0.25, linewidth=1, label=f'Raw {chan} $\AA$')
        ax.plot(s_smooth.index, s_smooth.values, color=color_map[chan], linewidth=2.5, label='Smoothed')
        
        # Find and mark the Peak
        peak_time = s_smooth.idxmax()
        peak_val = s_smooth.max()
        
        # Plot the dot using the SAME color as the line (no longer red)
        ax.plot(peak_time, peak_val, marker='o', color=color_map[chan], markersize=7)
        
        # Pin the text to the TOP-LEFT, matching the line color, standard weight
        ax.text(0.02, 0.75, f"Peak Time: {peak_time.strftime('%H:%M:%S')} UTC", 
                transform=ax.transAxes, color=color_map[chan], fontsize=12)

        # Move legend to the TOP-RIGHT
        ax.legend(loc='upper right', framealpha=0.9)
        ax.grid(True, linestyle='--')

# ==========================================
# 4. FINAL GLOBAL FORMATTING
# ==========================================
# ==========================================
# 4. FINAL GLOBAL FORMATTING
# ==========================================
fig.supylabel("Total Intensity (DN/s)", fontsize=16, x=0.04)

axes[0].set_title("Multi-Thermal Evolution of the October 3, 2024 X9.0 Flare", fontsize=18, pad=15)
axes[-1].set_xlabel("Time (UTC)", fontsize=16)

axes[-1].xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
plt.subplots_adjust(hspace=0.05, left=0.08) 

plt.show()