import matplotlib.pyplot as plt
from sunpy.timeseries import TimeSeries
path= r"D:\Dissertation\DATA\GOES\sci_xrsf-l2-flx1s_g18_d20241003_v2-2-1.nc"
goes=TimeSeries(path)
goes.peek()
df=goes.to_dataframe()
peaktime=df['xrsb'].idxmax()
peakflux=df['xrsb'].max()
print(f"Peak time: {peaktime}, Peak flux: {peakflux}")
plt.show()


