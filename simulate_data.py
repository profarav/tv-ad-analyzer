"""
simulate_data.py
Generates realistic video ad spend data across Meta, TikTok, YouTube, and CTV
for Creatify-adjacent verticals: eCommerce, SaaS, Mobile Apps, DTC, Creator Economy.
"""

import numpy as np
import pandas as pd
import os

SEED = 42
rng = np.random.default_rng(SEED)

BRANDS = {
    "eCommerce":       ["Cartly", "Velora", "Bundlr", "Shoppio", "Patchwork"],
    "SaaS":            ["Stackify", "Flowdesk", "Nexlio", "Draftbit", "Klearbit"],
    "Mobile Apps":     ["Glyph", "Routr", "Taskly", "Notio", "Vaultly"],
    "DTC":             ["Graze", "Hatchful", "Kindling", "Sprig", "Golde"],
    "Creator Economy": ["Launchpad", "Clipsync", "Stackr", "Fanflow", "Creatorly"],
}

CHANNELS = ["Meta", "TikTok", "YouTube", "CTV"]

QUARTERS = [
    "Q1 2023", "Q2 2023", "Q3 2023", "Q4 2023",
    "Q1 2024", "Q2 2024", "Q3 2024", "Q4 2024",
]

# Seasonal multipliers — Q4 holiday spike, Q1 new-year push
SEASON = {"Q1": 1.10, "Q2": 0.90, "Q3": 0.95, "Q4": 1.30}

# Base CPM-weighted spend per brand per quarter ($M)
BASE_SPEND = {
    "eCommerce":       (3.2, 0.9),
    "SaaS":            (2.8, 0.8),
    "Mobile Apps":     (3.0, 0.9),
    "DTC":             (2.5, 0.7),
    "Creator Economy": (2.0, 0.6),
}

# Platform budget allocation [Meta%, TikTok%, YouTube%, CTV%] per vertical per quarter
# Reflects TikTok's rise, YouTube's strength for SaaS/B2B, CTV declining as performance wins
PLATFORM_SHARES = {
    "eCommerce": [
        [0.40, 0.25, 0.20, 0.15],
        [0.38, 0.27, 0.21, 0.14],
        [0.36, 0.29, 0.22, 0.13],
        [0.35, 0.30, 0.22, 0.13],
        [0.33, 0.32, 0.23, 0.12],
        [0.32, 0.34, 0.23, 0.11],
        [0.30, 0.36, 0.24, 0.10],
        [0.28, 0.38, 0.24, 0.10],
    ],
    "SaaS": [
        [0.35, 0.15, 0.35, 0.15],
        [0.34, 0.16, 0.36, 0.14],
        [0.33, 0.18, 0.37, 0.12],
        [0.32, 0.20, 0.37, 0.11],
        [0.31, 0.22, 0.38, 0.09],
        [0.30, 0.24, 0.38, 0.08],
        [0.28, 0.26, 0.39, 0.07],
        [0.27, 0.28, 0.40, 0.05],
    ],
    "Mobile Apps": [
        [0.38, 0.30, 0.20, 0.12],
        [0.37, 0.32, 0.20, 0.11],
        [0.36, 0.34, 0.19, 0.11],
        [0.34, 0.36, 0.19, 0.11],
        [0.32, 0.38, 0.20, 0.10],
        [0.30, 0.40, 0.21, 0.09],
        [0.28, 0.42, 0.21, 0.09],
        [0.26, 0.44, 0.22, 0.08],
    ],
    "DTC": [
        [0.42, 0.20, 0.18, 0.20],
        [0.41, 0.21, 0.19, 0.19],
        [0.40, 0.23, 0.19, 0.18],
        [0.39, 0.24, 0.20, 0.17],
        [0.37, 0.26, 0.20, 0.17],
        [0.36, 0.28, 0.21, 0.15],
        [0.35, 0.29, 0.22, 0.14],
        [0.33, 0.31, 0.23, 0.13],
    ],
    "Creator Economy": [
        [0.30, 0.40, 0.20, 0.10],
        [0.28, 0.42, 0.21, 0.09],
        [0.26, 0.45, 0.21, 0.08],
        [0.24, 0.47, 0.22, 0.07],
        [0.22, 0.50, 0.22, 0.06],
        [0.20, 0.52, 0.23, 0.05],
        [0.18, 0.55, 0.23, 0.04],
        [0.16, 0.57, 0.24, 0.03],
    ],
}

# Base ROAS by platform — YouTube wins on intent, CTV is pure awareness
BASE_ROAS = {
    "Meta":    3.2,
    "TikTok":  2.8,
    "YouTube": 3.6,
    "CTV":     1.8,
}

# Vertical modifier — eCommerce/Mobile Apps are direct-response, SaaS/Creator are brand
ROAS_VERTICAL_MULT = {
    "eCommerce":       1.20,
    "SaaS":            0.90,
    "Mobile Apps":     1.10,
    "DTC":             1.00,
    "Creator Economy": 0.85,
}

rows = []
for vertical, brands in BRANDS.items():
    base_mu, base_sigma = BASE_SPEND[vertical]
    brand_scales = rng.lognormal(0, 0.35, len(brands))

    for qi, quarter in enumerate(QUARTERS):
        season_mult = SEASON[quarter[:2]]
        platform_share = PLATFORM_SHARES[vertical][qi]

        for bi, brand in enumerate(brands):
            total_spend = (
                base_mu * brand_scales[bi] * season_mult
                + rng.normal(0, base_sigma * 0.15)
            )
            total_spend = max(total_spend, 0.1)

            for ci, channel in enumerate(CHANNELS):
                spend = total_spend * platform_share[ci] * rng.uniform(0.93, 1.07)
                spend = max(spend, 0.02)

                # Estimated ROAS — improves slightly as measurement matures
                time_lift = 1 + (qi * 0.012)
                roas = (
                    BASE_ROAS[channel]
                    * ROAS_VERTICAL_MULT[vertical]
                    * time_lift
                    * rng.uniform(0.88, 1.12)
                )

                rows.append({
                    "brand":    brand,
                    "vertical": vertical,
                    "quarter":  quarter,
                    "channel":  channel,
                    "spend_m":  round(float(spend), 4),
                    "roas":     round(float(roas), 2),
                })

df = pd.DataFrame(rows)

os.makedirs("data", exist_ok=True)
df.to_csv("data/ad_spend.csv", index=False)

# Also write to Next.js public folder so the browser can fetch it directly
frontend_public = "frontend/public/data"
os.makedirs(frontend_public, exist_ok=True)
df.to_csv(f"{frontend_public}/ad_spend.csv", index=False)

print(f"Generated {len(df):,} rows → data/ad_spend.csv + frontend/public/data/ad_spend.csv")
print("\nSpend by vertical + channel ($M):")
print(df.groupby(["vertical", "channel"])["spend_m"].sum().unstack().round(1))
print("\nAvg ROAS by channel:")
print(df.groupby("channel")["roas"].mean().round(2))
