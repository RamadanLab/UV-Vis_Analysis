import os
import matplotlib.pyplot as plt
import tkinter as tk
from tkinter import filedialog
import numpy as np

# Note that this code was produced with the assistance of Microsoft Copilot.

e = 1.602176634e-19      # C
h = 6.62607015e-34       # J·s
c = 2.99792458e8         # m/s

# hc in eVnm
HC_EV_NM = h * c * 1e9 / e

# 1 eV = 8065.54429 cm^-1
INVERSE_CM_PER_EV = 8065.54429


def read_dpt_file(filepath):
    """
    Reads a two-column DPT file.

    Column 1 = wavenumber (cm^-1)
    Column 2 = absorbance
    """

    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    x_values = []
    y_values = []

    with open(filepath, "r", encoding="utf-8") as file:

        for line in file:

            columns = line.strip().split()

            if len(columns) < 2:
                continue

            try:
                x_values.append(float(columns[0]))
                y_values.append(float(columns[1]))

            except ValueError:
                continue

    return np.array(x_values), np.array(y_values)


def select_files():

    root = tk.Tk()
    root.withdraw()

    file_paths = filedialog.askopenfilenames(
        title="Select UV-Vis Files",
        filetypes=[("DPT files", "*.dpt")]
    )

    root.destroy()

    return file_paths


def select_save_folder():

    root = tk.Tk()
    root.withdraw()

    folder = filedialog.askdirectory(
        title="Choose folder to save figure"
    )

    root.destroy()

    return folder


def wavenumber_to_energy(wavenumber_cm1):
    # cm^-1 to eV
    return wavenumber_cm1 / INVERSE_CM_PER_EV


def energy_to_wavelength(energy_ev):
    # eV to nm
    return HC_EV_NM / energy_ev


def wavelength_to_energy(wavelength_nm):
    # nm to eV
    return HC_EV_NM / wavelength_nm


selected_file_paths = select_files()

if not selected_file_paths:
    raise SystemExit("No files selected.")

print("\nSelected files:")

for fp in selected_file_paths:
    print(fp)

fig, ax1 = plt.subplots(figsize=(8, 6))

ax1.set_xlabel("Energy (eV)")
ax1.set_ylabel("Absorbance")

ax1.tick_params(
    axis="both",
    which="both",
    direction="in",
    top=False,
    right=True
)

ax2 = ax1.secondary_xaxis(
    "top",
    functions=(
        energy_to_wavelength,
        wavelength_to_energy
    )
)

ax2.set_xlabel("Wavelength (nm)")

ax2.tick_params(
    axis="x",
    which="both",
    direction="in"
)

for file_path in selected_file_paths:

    try:

        wavenumbers, absorbance = read_dpt_file(file_path)

        energy = wavenumber_to_energy(wavenumbers)
        sort_idx = np.argsort(energy)

        energy = energy[sort_idx]
        absorbance = absorbance[sort_idx]

        default_label = os.path.splitext(
            os.path.basename(file_path)
        )[0]

        custom_label = input(
            f"\nLabel for '{default_label}' "
            "(Enter = keep filename): "
        ).strip()

        label = custom_label if custom_label else default_label

        ax1.plot(
            energy,
            absorbance,
            linewidth=1.5,
            label=label
        )

    except Exception as err:

        print(f"\nFailed to read {file_path}")
        print(err)

ax1.legend()

ax1.grid(
    True,
    alpha=0.3
)

save_folder = select_save_folder()

if save_folder:

    save_path_pdf = os.path.join(
        save_folder,
        "UVVis_figure.pdf"
    )

    fig.savefig(
        save_path_pdf,
        bbox_inches="tight"
    )

    print(f"\nFigure saved:\n{save_path_pdf}")

plt.show()