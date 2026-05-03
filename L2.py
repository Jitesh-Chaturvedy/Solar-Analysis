import os
import glob
import datetime
import sunpy.map
from aiapy.calibrate import register
import warnings
from astropy.io.fits.verify import VerifyWarning

warnings.simplefilter('ignore', VerifyWarning)

# =========================
# USER INPUT
# =========================
input_dir = r"D:\Dissertation\DATA\AIA1700"
output_dir = r"D:\\Dissertation\DATA\\AIAL2\\1700"
log_file = r"D:\Dissertation\DATA\AIAL2\\1700\processing_log.txt"

# Create output folder if needed
os.makedirs(output_dir, exist_ok=True)

# Get all FITS files
fits_files = glob.glob(os.path.join(input_dir, "*.fits"))

total_files = len(fits_files)
print(f"Total FITS files found: {total_files}")

# =========================
# LOGGING FUNCTION
# =========================
def write_log(message):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_file, "a") as f:
        f.write(f"[{timestamp}] {message}\n")

write_log(f"----- Processing started | Total files: {total_files} -----")

# =========================
# MAIN LOOP
# =========================
for i, file in enumerate(fits_files):

    try:
        print(f"[{i+1}/{total_files}] Processing: {file}")
        write_log(f"START: {file}")

        # Load FITS (memory-safe)
        m = sunpy.map.Map(file, memmap=True)

        # Normalize exposure
        exptime = m.exposure_time.to_value()  # in seconds
        m_norm = m / exptime

        # Register (alignment + scaling)
        m_reg = register(m_norm)

        # Output filename
        filename = os.path.basename(file)
        output_path = os.path.join(output_dir, filename)

        # Save processed file
        m_reg.save(output_path, overwrite=True)

        write_log(f"SUCCESS: {file}")

    except Exception as e:
        error_msg = f"ERROR: {file} | {str(e)}"
        print(error_msg)
        write_log(error_msg)

write_log("----- Processing completed -----")
print("All files processed.")