from sunpy.net import Fido, attrs as a
import astropy.units as u
start_time = '2026-04-23 08:00:00'
end_time   = '2026-04-24 09:00:00'
data = Fido.search(
    a.Time(start_time, end_time),
    a.Instrument('XRS'),
    
)
print(data)
# Download the data
downloaded_files = Fido.fetch(data, path=r"D:\XRS_Data\{file}")


