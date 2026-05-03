import os
from sunpy.net import Fido, attrs as a
import astropy.units as u

def download_aia_data():
    # The list of wavelengths
    wavelengths = [171]
    # Folder to save the downloaded data 
    base_dir = r"C:\SDO_AIA_Data"
    start_time = '2025-05-14 08:24:00'
    end_time   = '2025-05-14 08:26:00'
    
    print(f"Searching for AIA data between {start_time} and {end_time}...")
    
    for wl in wavelengths:
        folder_path = os.path.join(base_dir, f"{wl}A")
        os.makedirs(folder_path, exist_ok=True)
        query = Fido.search(
            a.Time(start_time, end_time),
            a.Instrument.aia,
            a.Wavelength(wl * u.angstrom)
        )
        
        if query.file_num > 0:
            print(f"\nFound {query.file_num} file(s) for {wl}A. Downloading to {folder_path}...")
            # Download the files to the designated folder
            Fido.fetch(query, path=os.path.join(folder_path, '{file}'))
        else:
            print(f"\nNo data found for {wl}A in the specified time range.")

if __name__ == "__main__":
    download_aia_data()
    print("\nDownload process complete!")