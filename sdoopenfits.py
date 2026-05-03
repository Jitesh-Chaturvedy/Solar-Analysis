from astropy.io import fits
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize

# Open the SDOA IAFITS level 1.5 file
fits_file = r"D:\Dissertation\DATA\AIAL2\94\aia.lev1_euv_12s.2024-10-03T114449Z.94.image_lev1.fits"

with fits.open(fits_file) as hdul:
    # Display file structure
    hdul.info()

    # Get the primary data
    data = hdul[0].data
    header = hdul[0].header

    # Create a simple plot
    fig, ax = plt.subplots(figsize=(10, 8))

    if data.ndim == 2:
        # 2D image data
        image = np.asarray(data, dtype=float)
    elif data.ndim == 3:
        # 3D data, plot first slice
        image = np.asarray(data[0], dtype=float)
    else:
        raise ValueError(f"Unsupported FITS data dimensions: {data.ndim}")

    finite_mask = np.isfinite(image)
    if not finite_mask.any():
        raise ValueError("No finite pixel values found in the FITS image.")

    finite_values = image[finite_mask]
    vmin, vmax = np.percentile(finite_values, [1, 99])
    if np.isclose(vmin, vmax):
        vmin = float(finite_values.min())
        vmax = float(finite_values.max())

    im = ax.imshow(
        image,
        cmap="plasma",
        origin="lower",
        norm=Normalize(vmin=vmin, vmax=vmax),
    )
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Intensity")

    plt.title(f'SDOA IAFITS Level 1.5 - {fits_file}')
    plt.xlabel('X')
    plt.ylabel('Y')
    plt.tight_layout()
    plt.show()
