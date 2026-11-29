
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# ==========================================================
# CHANGE THESE SETTINGS FOR EACH S5 EXPERIMENT
# ==========================================================

FILE = "Id_vd.txt"  # Your combined LTspice export

PARAMETER = "VTH0"
VALUES = ["0.30 V", "0.423 V", "0.55 V"]

VDS_FOR_IDVG = 0.4   # ID-VG plot: fixed drain voltage
VGS_FOR_IDVD = 1.1   # ID-VD plot: fixed gate voltage

# ==========================================================
# LOAD DATA
# ==========================================================

df = pd.read_csv(FILE, sep=r"\s+", comment=";")
df.columns = df.columns.str.strip()

print("Columns found:", df.columns.tolist())
print("Rows loaded:", len(df))

# Expected voltage/current columns from LTspice
required = ["V(vg)", "V(vd)", "Id(M1)"]

for col in required:
    if col not in df.columns:
        raise ValueError(
            f"Missing column: {col}\n"
            f"Columns found: {df.columns.tolist()}"
        )

# Convert data columns to numbers
for col in required:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=required)

# ==========================================================
# IDENTIFY THE THREE SIMULATION STEPS
# ==========================================================

# If your file has a Step column, use it.
# Otherwise, this assumes each parameter sweep has three
# equally sized blocks of rows, in low/nominal/high order.
step_col = next(
    (c for c in df.columns if c.lower() in
     ["step", "stepping", "run", "sweep"]),
    None
)

if step_col is not None:
    step_ids = sorted(df[step_col].dropna().unique())
    if len(step_ids) != 3:
        raise ValueError(
            f"Expected 3 simulation steps, found {len(step_ids)}: "
            f"{step_ids}"
        )
    df["_step_id"] = df[step_col]
else:
    print(
        "\nNo Step column detected. Using three equal row blocks."
        "\nCheck that the file really stores the three runs in"
        " separate, equally sized blocks."
    )
    if len(df) % 3 != 0:
        raise ValueError(
            "The data cannot be split into three equal blocks. "
            "Please check the LTspice export format."
        )
    block_size = len(df) // 3
    df["_step_id"] = np.repeat(
        [0, 1, 2], block_size
    )
    step_ids = [0, 1, 2]

# ==========================================================
# PLOT BOTH CHARACTERISTICS
# ==========================================================

fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(14, 5.5)
)

colors = ["tab:blue", "tab:orange", "tab:green"]

for i, step_id in enumerate(step_ids):
    data = df[df["_step_id"] == step_id].copy()
    label = f"{PARAMETER} = {VALUES[i]}"

    # ---------------- ID-VG ----------------
    # Select VDS approximately equal to 0.4 V.
    idvg = data[
        np.isclose(
            data["V(vd)"], VDS_FOR_IDVG, atol=1e-4
        )
    ].sort_values("V(vg)")

    if not idvg.empty:
        ax1.plot(
            idvg["V(vg)"],
            idvg["Id(M1)"].abs() * 1e6,
            color=colors[i],
            linewidth=2,
            label=label
        )
    else:
        print(
            f"Step {step_id}: no VDS={VDS_FOR_IDVG} V "
            "points found for ID-VG."
        )

    # ---------------- ID-VD ----------------
    # Select VGS approximately equal to 1.1 V.
    idvd = data[
        np.isclose(
            data["V(vg)"], VGS_FOR_IDVD, atol=1e-4
        )
    ].sort_values("V(vd)")

    if not idvd.empty:
        ax2.plot(
            idvd["V(vd)"],
            idvd["Id(M1)"].abs() * 1e6,
            color=colors[i],
            linewidth=2,
            label=label
        )
    else:
        print(
            f"Step {step_id}: no VGS={VGS_FOR_IDVD} V "
            "points found for ID-VD."
        )

# ==========================================================
# GRAPH FORMATTING
# ==========================================================

ax1.set_title(
    f"ID-VG: {PARAMETER} variation "
    f"(VDS = {VDS_FOR_IDVG} V)"
)
ax1.set_xlabel("VGS (V)")
ax1.set_ylabel("ID (µA)")
ax1.grid(True, linestyle="--", alpha=0.5)
ax1.legend()

ax2.set_title(
    f"ID-VD: {PARAMETER} variation "
    f"(VGS = {VGS_FOR_IDVD} V)"
)
ax2.set_xlabel("VDS (V)")
ax2.set_ylabel("ID (µA)")
ax2.grid(True, linestyle="--", alpha=0.5)
ax2.legend()

plt.tight_layout()

# Save the figure before showing it
output = f"S5_{PARAMETER}_overlay.png"
plt.savefig(output, dpi=300, bbox_inches="tight")
plt.show()

print(f"\nGraph saved as: {output}")
