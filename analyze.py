"""
analyze.py
TV Ad Spend Analyzer — Brand Share by Industry Vertical
Produces publication-ready charts saved to outputs/
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import numpy as np
import os

# ── Style ─────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    "font.family":       "DejaVu Sans",
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "axes.grid":         True,
    "grid.color":        "#e8e8e8",
    "grid.linewidth":    0.8,
    "figure.dpi":        150,
    "savefig.bbox":      "tight",
    "savefig.facecolor": "white",
})

PALETTE = {
    "Fintech":  "#1a56b0",
    "Wellness": "#2ca06e",
    "Apparel":  "#e85c2b",
    "Home":     "#9b59b6",
    "CPG":      "#e6b800",
}
STREAM_COLOR  = "#1a56b0"
LINEAR_COLOR  = "#b0c4de"

os.makedirs("outputs", exist_ok=True)

# ── Load ───────────────────────────────────────────────────────────────────────
df = pd.read_csv("data/tv_ad_spend.csv")
QUARTERS = df["quarter"].unique().tolist()

# ─────────────────────────────────────────────────────────────────────────────
# Chart 1 — Brand Share of Total Spend by Vertical (latest quarter)
# ─────────────────────────────────────────────────────────────────────────────
latest = df[df["quarter"] == QUARTERS[-1]]
brand_total = latest.groupby(["vertical", "brand"])["spend_m"].sum().reset_index()

fig, axes = plt.subplots(1, 5, figsize=(18, 5))
fig.suptitle("Brand Share of TV Ad Spend by Vertical  ·  Q4 2024",
             fontsize=14, fontweight="bold", y=1.02)

for ax, (vertical, group) in zip(axes, brand_total.groupby("vertical")):
    group = group.sort_values("spend_m", ascending=False)
    total = group["spend_m"].sum()
    shares = group["spend_m"] / total * 100
    color = PALETTE[vertical]

    alphas = [1.0 - i * 0.14 for i in range(len(group))]
    bars = []
    for (_, row), alpha in zip(group.iterrows(), alphas):
        b = ax.barh(row["brand"], row["spend_m"] / (group["spend_m"].sum()) * 100,
                    color=color, alpha=alpha, edgecolor="white", linewidth=0.5)
        bars.append(b[0])
    shares = group["spend_m"] / group["spend_m"].sum() * 100

    for bar, val in zip(bars, shares):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{val:.0f}%", va="center", fontsize=8.5, color="#444")

    ax.set_title(vertical, fontsize=11, fontweight="bold", color=color)
    ax.set_xlabel("Share of Vertical Spend (%)", fontsize=8)
    ax.set_xlim(0, 50)
    ax.invert_yaxis()
    ax.tick_params(labelsize=8.5)

plt.tight_layout()
plt.savefig("outputs/1_brand_share_by_vertical.png")
plt.close()
print("✓ Chart 1 saved")

# ─────────────────────────────────────────────────────────────────────────────
# Chart 2 — Total Vertical Spend Over Time (stacked area)
# ─────────────────────────────────────────────────────────────────────────────
vert_q = df.groupby(["quarter", "vertical"])["spend_m"].sum().unstack("vertical")
vert_q = vert_q[list(PALETTE.keys())]  # consistent order

fig, ax = plt.subplots(figsize=(12, 5))
x = range(len(QUARTERS))

bottoms = np.zeros(len(QUARTERS))
for vertical in PALETTE:
    vals = vert_q[vertical].values
    ax.bar(x, vals, bottom=bottoms,
           color=PALETTE[vertical], label=vertical, width=0.6, edgecolor="white")
    bottoms += vals

ax.set_xticks(list(x))
ax.set_xticklabels(QUARTERS, rotation=30, ha="right", fontsize=9)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v:.0f}M"))
ax.set_title("Total TV Ad Spend by Vertical — 8-Quarter Trend",
             fontsize=13, fontweight="bold")
ax.set_ylabel("Total Spend ($M)")
ax.legend(loc="upper left", frameon=False, fontsize=9)
plt.tight_layout()
plt.savefig("outputs/2_vertical_spend_trend.png")
plt.close()
print("✓ Chart 2 saved")

# ─────────────────────────────────────────────────────────────────────────────
# Chart 3 — Streaming vs Linear Share Shift by Vertical
# ─────────────────────────────────────────────────────────────────────────────
ch_q = df.groupby(["quarter", "vertical", "channel"])["spend_m"].sum().reset_index()
ch_pct = ch_q.copy()
totals = ch_q.groupby(["quarter", "vertical"])["spend_m"].transform("sum")
ch_pct["pct"] = ch_q["spend_m"] / totals * 100
streaming_pct = ch_pct[ch_pct["channel"] == "Streaming"].pivot(
    index="quarter", columns="vertical", values="pct"
)

fig, ax = plt.subplots(figsize=(12, 5))
for vertical in PALETTE:
    ax.plot(QUARTERS, streaming_pct[vertical],
            marker="o", linewidth=2.2, markersize=5,
            color=PALETTE[vertical], label=vertical)

ax.axhline(50, color="#aaa", linestyle="--", linewidth=1, label="50% threshold")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.0f}%"))
ax.set_title("Streaming Share of TV Ad Spend by Vertical — 8-Quarter Trend",
             fontsize=13, fontweight="bold")
ax.set_ylabel("% of Spend on Streaming")
ax.set_xticks(range(len(QUARTERS)))
ax.set_xticklabels(QUARTERS, rotation=30, ha="right", fontsize=9)
ax.legend(frameon=False, fontsize=9)
ax.set_ylim(0, 80)
plt.tight_layout()
plt.savefig("outputs/3_streaming_share_by_vertical.png")
plt.close()
print("✓ Chart 3 saved")

# ─────────────────────────────────────────────────────────────────────────────
# Chart 4 — Top 3 Brands per Vertical: Streaming vs Linear (latest quarter)
# ─────────────────────────────────────────────────────────────────────────────
top3 = (brand_total.sort_values("spend_m", ascending=False)
        .groupby("vertical", group_keys=False)
        .head(3)
        .reset_index(drop=True))

ch_latest = (df[df["quarter"] == QUARTERS[-1]]
             .groupby(["vertical", "brand", "channel"])["spend_m"].sum()
             .reset_index())

top3_ch = ch_latest[ch_latest["brand"].isin(top3["brand"])]
top3_ch = top3_ch.merge(top3[["vertical", "brand"]], on=["vertical", "brand"])

fig, axes = plt.subplots(1, 5, figsize=(18, 5), sharey=False)
fig.suptitle("Top 3 Brands: Streaming vs Linear Spend  ·  Q4 2024",
             fontsize=13, fontweight="bold", y=1.02)

for ax, (vertical, group) in zip(axes, top3_ch.groupby("vertical")):
    brands = group["brand"].unique()
    x = np.arange(len(brands))
    s_vals = [group[(group["brand"] == b) & (group["channel"] == "Streaming")]["spend_m"].sum() for b in brands]
    l_vals = [group[(group["brand"] == b) & (group["channel"] == "Linear")]["spend_m"].sum() for b in brands]

    ax.bar(x - 0.2, s_vals, width=0.38, color=STREAM_COLOR, label="Streaming")
    ax.bar(x + 0.2, l_vals, width=0.38, color=LINEAR_COLOR, label="Linear")
    ax.set_xticks(x)
    ax.set_xticklabels(brands, rotation=25, ha="right", fontsize=8.5)
    ax.set_title(vertical, fontsize=11, fontweight="bold", color=PALETTE[vertical])
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"${v:.1f}M"))
    ax.tick_params(labelsize=8)

handles = [mpatches.Patch(color=STREAM_COLOR, label="Streaming"),
           mpatches.Patch(color=LINEAR_COLOR, label="Linear")]
fig.legend(handles=handles, loc="lower center", ncol=2,
           frameon=False, fontsize=9, bbox_to_anchor=(0.5, -0.08))
plt.tight_layout()
plt.savefig("outputs/4_top3_streaming_vs_linear.png")
plt.close()
print("✓ Chart 4 saved")

# ─────────────────────────────────────────────────────────────────────────────
# Chart 5 — Brand Concentration Index (Herfindahl) per Vertical over time
# Measures how evenly spend is distributed across brands in a vertical
# ─────────────────────────────────────────────────────────────────────────────
def hhi(series):
    shares = series / series.sum()
    return (shares ** 2).sum()

conc = (df.groupby(["quarter", "vertical", "brand"])["spend_m"]
        .sum()
        .reset_index()
        .groupby(["quarter", "vertical"])
        .apply(lambda g: hhi(g["spend_m"]))
        .reset_index(name="hhi"))

conc_pivot = conc.pivot(index="quarter", columns="vertical", values="hhi")

fig, ax = plt.subplots(figsize=(12, 5))
for vertical in PALETTE:
    ax.plot(QUARTERS, conc_pivot[vertical],
            marker="s", linewidth=2, markersize=5,
            color=PALETTE[vertical], label=vertical)

ax.set_title("Brand Concentration Index (HHI) by Vertical — 8 Quarters\n"
             "Higher = more dominated by one brand; Lower = more competitive",
             fontsize=12, fontweight="bold")
ax.set_ylabel("Herfindahl-Hirschman Index")
ax.set_xticks(range(len(QUARTERS)))
ax.set_xticklabels(QUARTERS, rotation=30, ha="right", fontsize=9)
ax.legend(frameon=False, fontsize=9)
plt.tight_layout()
plt.savefig("outputs/5_brand_concentration_hhi.png")
plt.close()
print("✓ Chart 5 saved")

print("\n✅ All charts saved to outputs/")
