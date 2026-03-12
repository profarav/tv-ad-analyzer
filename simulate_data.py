"""
simulate_data.py
Generates realistic DTC TV ad spend data modeled after brands
in Tatari's client verticals: Fintech, Wellness, Apparel, Home, CPG.
"""

import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)

BRANDS = {
    "Fintech":   ["Chime", "Current", "Brigit", "Varo", "Dave"],
    "Wellness":  ["Calm", "Hims", "Noom", "BetterHelp", "Headspace"],
    "Apparel":   ["Tecovas", "Manscaped", "UNTUCKit", "True Classic", "Bombas"],
    "Home":      ["Saatva", "Purple", "Nectar", "Tuft & Needle", "Helix"],
    "CPG":       ["Liquid I.V.", "AG1", "Olly", "LMNT", "Bloom"],
}

CHANNELS = ["Linear", "Streaming"]

QUARTERS = ["Q1 2023", "Q2 2023", "Q3 2023", "Q4 2023",
            "Q1 2024", "Q2 2024", "Q3 2024", "Q4 2024"]

# Seasonal multipliers (Q4 = holiday spike, Q1 = new year push)
SEASON = {"Q1": 1.10, "Q2": 0.90, "Q3": 0.95, "Q4": 1.30}

# Industry-level streaming adoption curves (fraction of spend on streaming)
STREAMING_SHARE = {
    "Fintech":  [0.38, 0.41, 0.44, 0.46, 0.50, 0.53, 0.57, 0.60],
    "Wellness": [0.42, 0.45, 0.48, 0.50, 0.54, 0.57, 0.61, 0.64],
    "Apparel":  [0.30, 0.33, 0.35, 0.37, 0.41, 0.44, 0.47, 0.50],
    "Home":     [0.25, 0.28, 0.30, 0.33, 0.37, 0.40, 0.43, 0.46],
    "CPG":      [0.20, 0.22, 0.25, 0.27, 0.30, 0.33, 0.36, 0.39],
}

# Base quarterly spend per brand ($M), varies by vertical maturity
BASE_SPEND = {
    "Fintech":  (3.5, 1.2),
    "Wellness": (3.0, 1.0),
    "Apparel":  (1.8, 0.7),
    "Home":     (2.2, 0.9),
    "CPG":      (2.5, 0.8),
}

rows = []
for vertical, brands in BRANDS.items():
    base_mu, base_sigma = BASE_SPEND[vertical]
    # Each brand gets a persistent scale factor
    brand_scales = rng.lognormal(0, 0.35, len(brands))

    for qi, quarter in enumerate(QUARTERS):
        season_mult = SEASON[quarter[:2]]
        stream_frac = STREAMING_SHARE[vertical][qi]

        for bi, brand in enumerate(brands):
            total_spend = (
                base_mu * brand_scales[bi] * season_mult
                + rng.normal(0, base_sigma * 0.15)
            )
            total_spend = max(total_spend, 0.1)

            streaming = total_spend * stream_frac * rng.uniform(0.93, 1.07)
            linear    = total_spend - streaming

            for ch, spend in [("Streaming", streaming), ("Linear", linear)]:
                rows.append({
                    "brand":    brand,
                    "vertical": vertical,
                    "quarter":  quarter,
                    "channel":  ch,
                    "spend_m":  round(spend, 3),
                })

df = pd.DataFrame(rows)
df.to_csv("data/tv_ad_spend.csv", index=False)
print(f"Generated {len(df):,} rows → data/tv_ad_spend.csv")
print(df.groupby("vertical")["spend_m"].sum().round(1).to_string())
