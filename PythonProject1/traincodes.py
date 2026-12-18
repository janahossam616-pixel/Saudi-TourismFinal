
import matplotlib.pyplot as plt
import pandas as pd
import pyodbc
import seaborn as sns
import numpy as np
from adjustText import adjust_text
from scipy.stats import pearsonr

plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
sns.set_theme(style="whitegrid", context="notebook")

conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    r"SERVER=DESKTOP-IDTRCIL\SQLEXPRESS;"
    "DATABASE=SaudiTourism_DW;"
    "Trusted_Connection=yes;"
)

conn = pyodbc.connect(conn_str)

df_prices = pd.read_sql(
    "SELECT * FROM semantic.vw_hotel_pricing_vs_rating",
    conn
)

conn.close()

# Data Cleaning
df_plot = df_prices.copy()

for col in ["avg_price_sar", "avg_listing_rating", "total_listings"]:
    df_plot[col] = pd.to_numeric(df_plot[col], errors="coerce")

df_plot = df_plot.dropna(
    subset=["avg_price_sar", "avg_listing_rating"]
)

df_plot["city_label"] = (
    df_plot["city_name"]
    .astype(str)
    .str.replace(" Show on map", "", regex=False)
)

# Correlation
correlation, p_value = pearsonr(
    df_plot["avg_price_sar"],
    df_plot["avg_listing_rating"]
)

# Figure
fig, ax = plt.subplots(figsize=(14, 8))

sns.scatterplot(
    data=df_plot,
    x="avg_price_sar",
    y="avg_listing_rating",
    size="total_listings",
    hue="region",
    sizes=(60, 400),
    alpha=0.8,
    edgecolor="white",
    linewidth=0.7,
    palette="deep",
    ax=ax
)

# Trend Line
x = df_plot["avg_price_sar"]
y = df_plot["avg_listing_rating"]

slope, intercept = np.polyfit(x, y, 1)

x_line = np.linspace(x.min(), x.max(), 100)
y_line = slope * x_line + intercept

ax.plot(
    x_line,
    y_line,
    color="black",
    linestyle="--",
    linewidth=2,
    label="Trend Line"
)

# Label important cities
top_cities = df_plot.nlargest(10, "total_listings")

texts = []

for _, row in top_cities.iterrows():
    texts.append(
        ax.text(
            row["avg_price_sar"],
            row["avg_listing_rating"],
            row["city_label"],
            fontsize=9,
            fontweight="medium"
        )
    )

adjust_text(
    texts,
    ax=ax,
    arrowprops=dict(
        arrowstyle="-",
        color="gray",
        lw=0.6
    )
)

# Correlation annotation
ax.text(
    0.03,
    0.96,
    f"Pearson Correlation: {correlation:.3f}\n"
    f"P-value: {p_value:.4f}\n"
    f"Total Cities: {len(df_plot)}",
    transform=ax.transAxes,
    fontsize=11,
    verticalalignment="top",
    bbox=dict(
        boxstyle="round,pad=0.5",
        facecolor="white",
        edgecolor="gray",
        alpha=0.9
    )
)

# Titles
ax.set_title(
    "Hotel Average Price vs. Customer Rating by City",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Average Hotel Price (SAR)", fontsize=12)
ax.set_ylabel("Average Hotel Rating", fontsize=12)

ax.legend(
    title="Region / Number of Listings",
    bbox_to_anchor=(1.02, 1),
    loc="upper left"
)

ax.grid(True, linestyle="--", alpha=0.35)

plt.tight_layout()

plt.savefig(
    "eda_fig9_price_vs_rating_final.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
plt.close()

print("Pearson Correlation:", round(correlation, 3))
print("P-value:", round(p_value, 4))
print("Total Cities:", len(df_plot))
print("Saved: eda_fig9_price_vs_rating_final.png")
