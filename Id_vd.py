import pandas as pd
import matplotlib.pyplot as plt

# Read the CSV file
df = pd.read_csv("/Users/KETAN/Documents/LTspice/65 nm MOSFET/S8/idvd_real.csv")

# Pick the columns to plot 
x = df["drain TotalCurrent(IdVd_n10_des) X"]
y = df["drain TotalCurrent(IdVd_n10_des) Y"]

# Plot
plt.figure(figsize=(8, 5))
plt.plot(x, y, color="cyan", linewidth=2, label="y vs x")
plt.xlabel("x")
plt.ylabel("y")
plt.title("Id_Vd")
plt.grid(True)
plt.legend()
plt.show()