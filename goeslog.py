import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import sunpy.timeseries as ts
import datetime

# ---------------------------------------------------------
# 1. Load GOES Data
# ---------------------------------------------------------
# Replace with your actual GOES 1-second cadence filename
goes_file = r"D:\Dissertation\DATA\GOES\sci_xrsf-l2-flx1s_g18_d20241003_v2-2-1.nc"
goes = ts.TimeSeries(goes_file)

# Truncate data to the specific flare window
start_time = '2024-10-03 11:30'
end_time = '2024-10-03 13:30'
goes_flare = goes.truncate(start_time, end_time)

# Extract time arrays 
goes_df = goes_flare.to_dataframe()
goes_times = goes_df.index

# Extract the flux data
flux_long = goes_flare.quantity('xrsb').value  # 1-8 Angstroms (Primary Soft X-ray)
flux_short = goes_flare.quantity('xrsa').value # 0.5-4 Angstroms (Harder Soft X-ray)

# ---------------------------------------------------------
# 2. Create the Single-Curve Plot (Log Scale & UTC)
# ---------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 6))

# Plot ONLY the 1-8 Angstrom channel
ax.plot(goes_times, flux_long, label='GOES 1-8 $\AA$', color='red')

# To plot ONLY the 0.5-4 Angstrom channel instead, uncomment the line below 
# and comment out the red line above:
ax.plot(goes_times, flux_short, label='GOES 0.5-4 $\AA$', color='blue')

# Apply Log Scale
#ax.set_yscale('log')

# Format Labels and Grid
ax.set_ylabel('Flux (W/m$^2$)')
ax.set_xlabel('Time (UTC)')
ax.set_title('October 3, 2024 X9.0 Flare: Soft X-ray Evolution')
ax.legend(loc='upper right')
ax.grid(True, which='both', linestyle='--', alpha=0.5)

# Format the X-axis for Time
ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
ax.set_xlim([datetime.datetime.strptime(start_time, '%Y-%m-%d %H:%M'), 
             datetime.datetime.strptime(end_time, '%Y-%m-%d %H:%M')])

plt.tight_layout()
plt.show()