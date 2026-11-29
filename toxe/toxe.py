import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

idvg_file = "Id_vg vd 0.4 new.txt"
idvd_file = "Id_Vd at vg 1.1.txt"

parameter = "TOXE(nm)"
values = ["Low = 1.5", "Normal = 1.85", "High = 2.5"]

# Read LTspice TXT files
vg_data = pd.read_csv(idvg_file, sep=r"\s+", comment="S")
vd_data = pd.read_csv(idvd_file, sep=r"\s+", comment="S")

vg_data.columns = vg_data.columns.str.strip()
vd_data.columns = vd_data.columns.str.strip()

# Split the combined data into 3 sweeps
def split_sweeps(data, column):
    x = data[column].to_numpy()
    reset = np.where(np.diff(x) < -1e-9)[0] + 1
    edges = np.r_[0, reset, len(data)]
    runs = [
        data.iloc[edges[i]:edges[i + 1]].copy()
        for i in range(len(edges) - 1)
    ]

    if len(runs) != 3:
        raise ValueError(
            f"Expected 3 sweeps, found {len(runs)}. "
            "Check the format of your TXT file."
        )
    return runs

vg_runs = split_sweeps(vg_data, "V(vg)")
vd_runs = split_sweeps(vd_data, "V(vd)")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
colors = ["cyan", "black", "red"]

for i in range(3):
    label = f"{parameter} = {values[i]}"

    # ID-VG: VDS fixed at 0.4 V
    d = vg_runs[i]
    d = d[np.isclose(d["V(vd)"], 0.4, atol=1e-4)]
    d = d.sort_values("V(vg)")

    if not d.empty:
        ax1.plot(
            d["V(vg)"], np.abs(d["Id(M1)"]) * 1e6,
            color=colors[i], label=label
        )

    # ID-VD: VGS fixed at 1.1 V
    d = vd_runs[i]
    d = d[np.isclose(d["V(vg)"], 1.1, atol=1e-4)]
    d = d.sort_values("V(vd)")

    if not d.empty:
        ax2.plot(
            d["V(vd)"], np.abs(d["Id(M1)"]) * 1e6,
            color=colors[i], label=label
        )

ax1.set_title("ID-VG Characteristics (VD = 0.4V)")
ax1.set_xlabel("VGS (V)")
ax1.set_ylabel("ID (µA)")
ax1.grid(True)
ax1.legend()

ax2.set_title("ID-VD Characteristics (VG = 1.1V)")
ax2.set_xlabel("VDS (V)")
ax2.set_ylabel("ID (µA)")
ax2.grid(True)
ax2.legend()

plt.tight_layout()
plt.savefig("S5_overlay.png", dpi=300, bbox_inches="tight")
plt.show()
