import matplotlib.pyplot as plt
from sunpy.timeseries import TimeSeries
import pandas as pd

path = r"D:\XRS_Data\sci_xrsf-l2-avg1m_g18_d20260424_v2-2-1.nc"
goes = TimeSeries(path)
df = goes.to_dataframe()

# --- Find peaks ---
peaktime_b = df['xrsb'].idxmax()
peakflux_b = df['xrsb'].max()

peaktime_a = df['xrsa'].idxmax()
peakflux_a = df['xrsa'].max()

# --- Plotting ---
fig, ax = plt.subplots(figsize=(10, 6))
goes.plot(axes=ax)

# --- Soft X-ray (xrsb) Annotation ---
ax.plot(pd.Timestamp(peaktime_b), peakflux_b, marker='o', color='red', markersize=8)

# Format the text: Time (HH:MM:SS) and Flux (Scientific Notation)
text_b = f"{peaktime_b.strftime('%H:%M:%S')} UTC\n{peakflux_b:.2e} W/m²"

ax.annotate(text_b, 
            xy=(pd.Timestamp(peaktime_b), peakflux_b), 
            xytext=(15, 0), # Offset the text 15 points to the right
            textcoords='offset points',
            color='red',
            fontsize=10,
            fontweight='bold',
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="red", alpha=0.8))

# --- Hard X-ray (xrsa) Annotation ---
ax.plot(pd.Timestamp(peaktime_a), peakflux_a, marker='o', color='blue', markersize=8)

text_a = f"{peaktime_a.strftime('%H:%M:%S')} UTC\n{peakflux_a:.2e} W/m²"

ax.annotate(text_a, 
            xy=(pd.Timestamp(peaktime_a), peakflux_a), 
            xytext=(15, -20), # Offset to the right and slightly down
            textcoords='offset points',
            color='blue',
            fontsize=10,
            fontweight='bold',
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="blue", alpha=0.8))

plt.title("GOES X-ray Flux Diagnostics")
plt.show()