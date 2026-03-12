# 📺 TV Ad Spend Analyzer

A Python analytics tool that models TV advertising spend across DTC brand verticals — analyzing brand share, streaming vs. linear channel shift, and market concentration over time.

Built to explore the kind of data and measurement questions that matter in modern TV advertising platforms.

---

## What It Does

**5 analyses across 5 DTC verticals** (Fintech, Wellness, Apparel, Home, CPG) using 8 quarters of simulated spend data modeled after real brand behavior:

| Chart | Analysis |
|-------|----------|
| `1_brand_share_by_vertical` | Which brands dominate each vertical in the latest quarter |
| `2_vertical_spend_trend` | Total TV ad spend over time, stacked by vertical |
| `3_streaming_share_by_vertical` | How fast each vertical is shifting from linear to streaming |
| `4_top3_streaming_vs_linear` | Top 3 brands in each vertical broken down by channel |
| `5_brand_concentration_hhi` | Herfindahl-Hirschman Index — competitive dynamics within verticals |

---

## Sample Output

### Brand Share by Vertical (Q4 2024)
![Brand Share](outputs/1_brand_share_by_vertical.png)

### Vertical Spend Trend (8 Quarters)
![Spend Trend](outputs/2_vertical_spend_trend.png)

### Streaming Share Shift by Vertical
![Streaming Share](outputs/3_streaming_share_by_vertical.png)

### Top 3 Brands: Streaming vs Linear
![Top 3](outputs/4_top3_streaming_vs_linear.png)

### Brand Concentration Index (HHI)
![HHI](outputs/5_brand_concentration_hhi.png)

---

## Key Insights (from simulated data)

- **Wellness and Fintech** are the fastest to shift spend toward streaming — both crossing 60% streaming share by Q4 2024
- **CPG verticals** remain the most linear-heavy, reflecting traditional TV buying patterns
- **Fintech** shows the most fragmented brand competition (low HHI), while **Apparel** tends toward concentration
- Q4 consistently drives a ~30% spend spike across all verticals, with Q1 showing a secondary new-year push

---

## Setup

```bash
git clone https://github.com/profarav/tv-ad-analyzer
cd tv-ad-analyzer
pip install -r requirements.txt

# Generate data
python simulate_data.py

# Run analysis + produce charts
python analyze.py
```

---

## Data Model

```
data/tv_ad_spend.csv
├── brand       — Brand name (e.g. Chime, Calm, Tecovas)
├── vertical    — Industry vertical (Fintech, Wellness, Apparel, Home, CPG)
├── quarter     — Quarter label (Q1 2023 – Q4 2024)
├── channel     — Linear or Streaming
└── spend_m     — Estimated spend in $M
```

Data is simulated using realistic distributions: lognormal brand scale factors, industry-specific streaming adoption curves, and seasonal multipliers derived from observed TV advertising patterns.

---

## Structure

```
tv-ad-analyzer/
├── simulate_data.py   — Generates realistic DTC TV ad spend data
├── analyze.py         — Runs all analyses and produces charts
├── data/
│   └── tv_ad_spend.csv
├── outputs/
│   ├── 1_brand_share_by_vertical.png
│   ├── 2_vertical_spend_trend.png
│   ├── 3_streaming_share_by_vertical.png
│   ├── 4_top3_streaming_vs_linear.png
│   └── 5_brand_concentration_hhi.png
└── requirements.txt
```

---

## Tech

- **Python 3.10+**
- `pandas` — data modeling and aggregation
- `matplotlib` / `seaborn` — visualization
- `numpy` — statistical simulation

---

*Built by [Arav Lohe](https://github.com/profarav)*
