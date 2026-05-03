import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import sunpy.timeseries as ts
from astropy.io import fits
from astropy.time import Time
import datetime

# ---------------------------------------------------------
# 1. Load GOES Data (Soft X-rays)
# ---------------------------------------------------------
goes_file = r"D:\Dissertation\DATA\GOES\sci_xrsf-l2-flx1s_g18_d20241003_v2-2-1.nc"
goes = ts.TimeSeries(goes_file)

start_time = '2024-10-03 11:30'
end_time = '2024-10-03 13:30'
goes_flare = goes.truncate(start_time, end_time)

goes_df = goes_flare.to_dataframe()
goes_times = goes_df.index
flux_long = goes_flare.quantity('xrsb').value 
flux_short = goes_flare.quantity('xrsa').value 
flux_derivative = np.gradient(flux_short)

# ---------------------------------------------------------
# 2. Load HEL1OS Data (Hard X-rays >30 keV)
# ---------------------------------------------------------
helios_file = r"D:\Dissertation\DATA\HEL1OS\hel1os_2026Mar12T014301128\HLS_20241003_120003_43190sec_lev1_V111\2024\10\03\HLS_20241003_120003_43190sec_lev1_V111\czt\lightcurve_czt1.fits" 

with fits.open(helios_file) as hdul:
    h_data = hdul[1].data 
    helios_time_obj = Time(h_data['MJD'], format='mjd')
    helios_times = helios_time_obj.datetime
    helios_counts = h_data['CTR'] 

# ---------------------------------------------------------
# 3. Load SoLEXS Data (Soft/Medium X-rays 2-22 keV)
# ---------------------------------------------------------
# UPDATE THIS PATH to your actual SoLEXS SDD2 .lc file
solexs_file = r"D:\Dissertation\DATA\SoLex\AL1_SLX_L1_20241003_v1.0\SDD2\AL1_SOLEXS_20241003_SDD2_L1.lc\AL1_SOLEXS_20241003_SDD2_L1.lc"

with fits.open(solexs_file) as hdul:
    # The manual specifies data is in the RATE extension (usually hdul[1])
    s_data = hdul[1].data 
    
    # Extract Time: Convert Unix Time directly to Python datetime objects
    solexs_time_obj = Time(s_data['TIME'], format='unix') 
    solexs_times = solexs_time_obj.datetime
    
    # Extract Counts: Counts per second in the 2-22 keV range
    solexs_counts = s_data['COUNTS']

# ---------------------------------------------------------
# 4. Create the 4-Panel Comparative Plot (Cleaned Log Scale)
# ---------------------------------------------------------
fig, (ax1, ax2, ax3, ax4) = plt.subplots(4, 1, figsize=(12, 12), sharex=True)
fig.subplots_adjust(hspace=0.1)

# Panel 1: GOES Soft X-rays
ax1.plot(goes_times, flux_long, label='GOES 1-8 $\AA$', color='red')
ax1.plot(goes_times, flux_short, label='GOES 0.5-4 $\AA$', color='blue')
ax1.set_yscale('log')
ax1.set_ylabel('Flux (W/m$^2$)')
ax1.legend(loc='upper right')
ax1.set_title('October 3, 2024 X9.0 Flare: Multi-Instrument X-ray Evolution')
ax1.grid(True, which='both', linestyle='--', alpha=0.5)

# Panel 2: GOES Derivative
# FIX: Raise the floor to 1e-7 to completely bury the numerical noise
safe_derivative = np.maximum(flux_derivative, 1e-7) 
ax2.plot(goes_times, safe_derivative, color='purple', label='GOES 0.5-4 $\AA$ Derivative')
ax2.set_yscale('log')
ax2.set_ylim(bottom=1e-7) # Lock the bottom of the axis to hide the flat floor
ax2.set_ylabel('d(Flux)/dt')
ax2.legend(loc='upper right')
ax2.grid(True, which='both', linestyle='--', alpha=0.5)

# Panel 3: SoLEXS (2-22 keV)
ax3.plot(solexs_times, solexs_counts, color='orange', label='SoLEXS SDD2 (2-22 keV)')
ax3.set_yscale('log')
ax3.set_ylim(bottom=100) # Hide the messy low-count baseline
ax3.set_ylabel('Counts / sec')
ax3.legend(loc='upper right')
ax3.grid(True, which='both', linestyle='--', alpha=0.5)

# Panel 4: HEL1OS Hard X-rays (>30 keV)
ax4.plot(helios_times, helios_counts, color='black', label='HEL1OS (>30 keV)')
ax4.set_yscale('log')

# THE FIX: Raise the bottom limit to 100 to hide the amplified background noise
ax4.set_ylim(bottom=100) 

ax4.set_ylabel('Counts / sec')
ax4.legend(loc='upper right')
ax4.grid(True, which='both', linestyle='--', alpha=0.5)

# Format the X-axis for Time
ax4.set_xlabel('Time (UTC)')
ax4.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
ax4.set_xlim([datetime.datetime.strptime(start_time, '%Y-%m-%d %H:%M'), 
              datetime.datetime.strptime(end_time, '%Y-%m-%d %H:%M')])

plt.show()