import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

file_path = "newone.txt"

# Threshold current criterion (A)
I_threshold = 1e-7

# Read LTspice exported data
data = pd.read_csv(file_path, sep=r"\s+", comment="S")

# Create two graphs
fig1, ax1 = plt.subplots(figsize=(9, 6))
fig2, ax2 = plt.subplots(figsize=(9, 6))

print("\nS2 EXTRACTED PARAMETERS")
print("=" * 45)

for vds, group in data.groupby("V(vd)"):

    group = group.sort_values("V(vg)")

    vgs = group["V(vg)"].to_numpy()
    ids = np.abs(group["Id(M1)"].to_numpy())

    # Blue for 0.05 V, red for 1.1 V
    if abs(vds - 0.05) < 0.001:
        colour = "blue"
        text_y = 0.97
    else:
        colour = "red"
        text_y = 0.70

    label = f"VDS = {vds:g} V"

    #EXTRACT ION AND IOFF
    ION = np.interp(1.1, vgs, ids)
    IOFF = np.interp(0.0, vgs, ids)

    # EXTRACT VTH
    # Constant-current criterion
    order = np.argsort(ids)
    sorted_ids = ids[order]
    sorted_vgs = vgs[order]

    if sorted_ids[0] <= I_threshold <= sorted_ids[-1]:
        VTH = np.interp(
            I_threshold, sorted_ids, sorted_vgs
        )
        vth_text = f"{VTH:.4f} V"
    else:
        VTH = None
        vth_text = "Outside data range"

    print(f"\n{label}")
    print(f"VTH  = {vth_text}")
    print(f"ION  = {ION:.4e} A ({ION * 1e6:.4f} uA)")
    print(f"IOFF = {IOFF:.4e} A ({IOFF * 1e6:.4f} uA)")

    # PLOT BOTH CURVES ON SAME GRAPHS
    ax1.plot(vgs, ids * 1e6,
             color=colour, label=label)

    ax2.semilogy(
        vgs, np.maximum(ids, 1e-15) * 1e6,
        color=colour, label=label
    )
    # Parameter box shown inside each graph
    info = (
        f"{label}\n"
        f"VTH  = {vth_text}\n"
        f"ION  = {ION * 1e6:.4f} uA\n"
        f"IOFF = {IOFF * 1e6:.4f} uA"
    )

    ax1.text(
        0.03, text_y, info,
        transform=ax1.transAxes,
        color=colour,
        fontsize=9,
        verticalalignment="top",
        bbox=dict(facecolor="white", alpha=0.85)
    )

    ax2.text(
        0.03, text_y, info,
        transform=ax2.transAxes,
        color=colour,
        fontsize=9,
        verticalalignment="top",
        bbox=dict(facecolor="white", alpha=0.85)
    )

#FORMAT LINEAR GRAPH
ax1.set_xlabel("VGS (V)")
ax1.set_ylabel("ID (uA)")
ax1.set_title("S2: ID-VGS for VDS Values - Linear Scale")
ax1.grid(True)
ax1.legend()
fig1.tight_layout()

#FORMAT LOG GRAPH
ax2.set_xlabel("VGS (V)")
ax2.set_ylabel("|ID| (uA)")
ax2.set_title("S2: ID-VGS for VDS Values - Log Scale")
ax2.grid(True, which="both")
ax2.legend()
fig2.tight_layout()
plt.show()
