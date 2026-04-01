"""
analyze.py
Video Ad Performance Analyzer — produces 6 publication-ready charts to outputs/
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import numpy as np
import os

# ── Dark theme ────────────────────────────────────────────────────────────────
BG       = "#08090c"
SURFACE  = "#161b22"
TEXT     = "#e2e4f0"
MUTED    = "#6b7280"
GRID_COL = "#1e2736"

plt.rcParams.update({
    "font.family":        "DejaVu Sans",
    "figure.facecolor":   BG,
    "axes.facecolor":     SURFACE,
    "axes.edgecolor":     GRID_COL,
    "axes.labelcolor":    TEXT,
    "axes.grid":          True,
    "grid.color":         GRID_COL,
    "grid.linewidth":     0.6,
    "grid.linestyle":     "--",
    "xtick.color":        MUTED,
    "ytick.color":        MUTED,
    "text.color":         TEXT,
    "legend.facecolor":   SURFACE,
    "legend.edgecolor":   GRID_COL,
    "legend.labelcolor":  TEXT,
    "figure.dpi":         150,
    "savefig.bbox":       "tight",
    "savefig.facecolor":  BG,
    "axes.spines.top":    False,
    "axes.spines.right":  False,
})

V_COLORS = {
    "eCommerce":       "#06b6d4",
    "SaaS":            "#8b5cf6",
    "Mobile Apps":     "#10b981",
    "DTC":             "#f59e0b",
    "Creator Economy": "#ef4444",
}
C_COLORS = {
    "Meta":    "#1877F2",
    "TikTok":  "#FF0050",
    "YouTube": "#FF4444",
    "CTV":     "#7c3aed",
}

VERTICALS = list(V_COLORS.keys())
CHANNELS  = list(C_COLORS.keys())

os.makedirs("outputs", exist_ok=True)

# ── Load ──────────────────────────────────────────────────────────────────────
df = pd.read_csv("data/ad_spend.csv")
QUARTERS = [
    "Q1 2023", "Q2 2023", "Q3 2023", "Q4 2023",
    "Q1 2024", "Q2 2024", "Q3 2024", "Q4 2024",
]
df["quarter"] = pd.Categorical(df["quarter"], categories=QUARTERS, ordered=True)

latest_q = QUARTERS[-1]
latest   = df[df["quarter"] == latest_q]


# ─────────────────────────────────────────────────────────────────────────────
# Chart 1 — Brand Share of Total Spend by Vertical  (latest quarter)
# ─────────────────────────────────────────────────────────────────────────────
brand_total = latest.groupby(["vertical", "brand"])["spend_m"].sum().reset_index()

fig, axes = plt.subplots(1, 5, figsize=(18, 5))
fig.suptitle(f"Brand Share of Video Ad Spend by Vertical  ·  {latest_q}",
             fontsize=13, fontweight="bold", y=1.02, color=TEXT)

for ax, (vertical, group) in zip(axes, brand_total.groupby("vertical")):
    group  = group.sort_values("spend_m", ascending=False)
    shares = group["spend_m"] / group["spend_m"].sum() * 100
    color  = V_COLORS[vertical]

    bars = []
    for i, (_, row) in enumerate(group.iterrows()):
        alpha = max(1.0 - i * 0.14, 0.35)
        b = ax.barh(row["brand"], shares.iloc[i],
                    color=color, alpha=alpha, edgecolor=BG, linewidth=0.5)
        bars.append(b[0])

    for bar, val in zip(bars, shares):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{val:.0f}%", va="center", fontsize=8, color=MUTED)

    ax.set_title(vertical, fontsize=10, fontweight="bold", color=color)
    ax.set_xlabel("Share (%)", fontsize=8)
    ax.set_xlim(0, 55)
    ax.invert_yaxis()
    ax.tick_params(labelsize=8)

plt.tight_layout()
plt.savefig("outputs/1_brand_share_by_vertical.png")
plt.close()
print("✓ Chart 1 saved")


# ─────────────────────────────────────────────────────────────────────────────
# Chart 2 — Total Video Ad Spend by Vertical — 8-Quarter Trend
# ─────────────────────────────────────────────────────────────────────────────
vert_q = df.groupby(["quarter", "vertical"])["spend_m"].sum().unstack("vertical")[VERTICALS]

fig, ax = plt.subplots(figsize=(12, 5))
x       = range(len(QUARTERS))
bottoms = np.zeros(len(QUARTERS))
for vertical in VERTICALS:
    vals = vert_q[vertical].values
    ax.bar(x, vals, bottom=bottoms,
           color=V_COLORS[vertical], label=vertical, width=0.65, edgecolor=BG)
    bottoms += vals

ax.set_xticks(list(x))
ax.set_xticklabels(QUARTERS, rotation=30, ha="right", fontsize=9)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v:.0f}M"))
ax.set_title("Total Video Ad Spend by Vertical — 8-Quarter Trend",
             fontsize=13, fontweight="bold")
ax.set_ylabel("Total Spend ($M)")
ax.legend(loc="upper left", frameon=True, fontsize=9)
plt.tight_layout()
plt.savefig("outputs/2_vertical_spend_trend.png")
plt.close()
print("✓ Chart 2 saved")


# ─────────────────────────────────────────────────────────────────────────────
# Chart 3 — Platform Share Shift over Time
# Which platforms are eating budget as TikTok rises and CTV recedes
# ─────────────────────────────────────────────────────────────────────────────
ch_q   = df.groupby(["quarter", "channel"])["spend_m"].sum().unstack("channel")[CHANNELS]
ch_pct = ch_q.div(ch_q.sum(axis=1), axis=0) * 100

fig, ax = plt.subplots(figsize=(12, 5))
for channel in CHANNELS:
    ax.plot(QUARTERS, ch_pct[channel],
            marker="o", linewidth=2.2, markersize=5,
            color=C_COLORS[channel], label=channel)
    ax.annotate(f"{ch_pct[channel].iloc[-1]:.1f}%",
                xy=(len(QUARTERS) - 1, ch_pct[channel].iloc[-1]),
                xytext=(4, 0), textcoords="offset points",
                color=C_COLORS[channel], fontsize=8.5, va="center")

ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.set_title("Platform Share Shift over Time — Budget Reallocation Q1 2023 → Q4 2024",
             fontsize=13, fontweight="bold")
ax.set_ylabel("% of Total Video Ad Budget")
ax.set_xticks(range(len(QUARTERS)))
ax.set_xticklabels(QUARTERS, rotation=30, ha="right", fontsize=9)
ax.set_ylim(0, 55)
ax.legend(frameon=True, fontsize=9)
plt.tight_layout()
plt.savefig("outputs/3_platform_share_shift.png")
plt.close()
print("✓ Chart 3 saved")


# ─────────────────────────────────────────────────────────────────────────────
# Chart 4 — Top Spenders by Platform  (Meta / TikTok / YouTube breakdown)
# ─────────────────────────────────────────────────────────────────────────────
q4_platform = (latest.groupby(["vertical", "channel"])["spend_m"]
               .sum().unstack("channel")[CHANNELS])

fig, ax = plt.subplots(figsize=(12, 5))
x     = np.arange(len(VERTICALS))
width = 0.20
for i, channel in enumerate(CHANNELS):
    offset = (i - 1.5) * width
    ax.bar(x + offset, q4_platform[channel],
           width=width, color=C_COLORS[channel], label=channel,
           alpha=0.92, edgecolor=BG)

ax.set_xticks(x)
ax.set_xticklabels(VERTICALS, fontsize=9.5)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v:.1f}M"))
ax.set_title(f"Top Spenders by Platform  ·  {latest_q}",
             fontsize=13, fontweight="bold")
ax.set_ylabel("Spend ($M)")
ax.legend(frameon=True, fontsize=9)
plt.tight_layout()
plt.savefig("outputs/4_top_spenders_by_platform.png")
plt.close()
print("✓ Chart 4 saved")


# ─────────────────────────────────────────────────────────────────────────────
# Chart 5 — Brand Concentration by Vertical (HHI)
# ─────────────────────────────────────────────────────────────────────────────
def hhi(series):
    shares = series / series.sum()
    return (shares ** 2).sum() * 10000

conc = (
    df.groupby(["quarter", "vertical", "brand"])["spend_m"]
    .sum()
    .reset_index()
    .groupby(["quarter", "vertical"])
    .apply(lambda g: hhi(g["spend_m"]))
    .reset_index(name="hhi")
)
conc_pivot = conc.pivot(index="quarter", columns="vertical", values="hhi")

fig, ax = plt.subplots(figsize=(12, 5))
for vertical in VERTICALS:
    ax.plot(QUARTERS, conc_pivot[vertical],
            marker="s", linewidth=2, markersize=5,
            color=V_COLORS[vertical], label=vertical)

ax.axhline(1500, color=MUTED, linestyle=":", linewidth=1, alpha=0.6)
ax.text(0.01, 1520, "Moderate Concentration →",
        transform=ax.get_yaxis_transform(), color=MUTED, fontsize=8, alpha=0.7)
ax.set_title("Brand Concentration by Vertical (HHI)\n"
             "Higher = dominated by one brand   ·   Lower = competitive spread",
             fontsize=12, fontweight="bold")
ax.set_ylabel("HHI Score (max 10,000)")
ax.set_xticks(range(len(QUARTERS)))
ax.set_xticklabels(QUARTERS, rotation=30, ha="right", fontsize=9)
ax.legend(frameon=True, fontsize=9)
plt.tight_layout()
plt.savefig("outputs/5_brand_concentration_hhi.png")
plt.close()
print("✓ Chart 5 saved")


# ─────────────────────────────────────────────────────────────────────────────
# Chart 6 — Estimated ROAS by Platform
# Directly mirrors what Creatify optimizes for — which platform returns most per $
# ─────────────────────────────────────────────────────────────────────────────
roas_data = (df.groupby(["channel", "vertical"])["roas"]
             .mean()
             .unstack("vertical")[VERTICALS])

fig, ax = plt.subplots(figsize=(11, 5))
x     = np.arange(len(CHANNELS))
width = 0.15
for i, vertical in enumerate(VERTICALS):
    offset = (i - 2) * width
    ax.bar(x + offset, roas_data[vertical],
           width=width, color=V_COLORS[vertical], label=vertical,
           alpha=0.92, edgecolor=BG)

ax.set_xticks(x)
ax.set_xticklabels(CHANNELS, fontsize=11)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.1f}x"))
ax.set_title("Estimated ROAS by Platform — Avg Across All Quarters",
             fontsize=13, fontweight="bold")
ax.set_ylabel("Estimated ROAS")
ax.set_ylim(0, 6)
ax.legend(frameon=True, fontsize=9)
plt.tight_layout()
plt.savefig("outputs/6_estimated_roas_by_platform.png")
plt.close()
print("✓ Chart 6 saved")

print("\n✅ All charts saved to outputs/")
