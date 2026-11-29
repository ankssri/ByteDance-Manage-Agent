# 2025 Retail Sales Executive Overview Report

## Executive Summary

In 2025, the business generated **$3.08M in total revenue** with **$717.9K in gross margin** (23.3% margin). Across 8,808 orders and 17,168 units sold, the average order value was $349.57.

The second half of the year showed strong momentum with **18.3% revenue growth** over H1 ($1.67M vs $1.41M), driven primarily by the holiday season (November and December). However, this growth came at the cost of margin compression — H2 margin was 23.0% vs 23.7% in H1.

Electronics dominates the product mix at 54% of revenue, while the West region leads sales. The biggest concern is the **Marketplace channel, which delivers only 17.6% gross margin** — roughly 7 percentage points below Store and Online channels.

---

## Key Findings

### Revenue & Margin Trends by Month

| Metric | Value |
|---|---|
| Total 2025 Revenue | $3,078,986 |
| Total Gross Margin | $717,866 |
| Overall Gross Margin % | 23.3% |
| Avg Order Value | $349.57 |
| H1 Revenue | $1,410,151 |
| H2 Revenue | $1,668,835 |
| **H2 vs H1 Growth** | **+18.3%** |
| H1 Margin % | 23.7% |
| H2 Margin % | 23.0% |

- **Best month:** December at **$405,350** (22.1% margin) — holiday peak
- **Second best:** November at **$344,819** (23.6% margin)
- **Worst month:** October at **$205,901** (22.8% margin)
- Margin % trended down in Q4 despite higher revenue, suggesting holiday discounting is eating into profitability.

### Best & Worst Regions

| Rank | Region | Revenue | Share | Margin % |
|---|---|---|---|---|
| 1 | **West** | **$854,777** | 27.8% | 23.0% |
| 2 | North | $776,084 | 25.2% | 23.7% |
| 3 | East | $770,358 | 25.0% | 23.5% |
| 4 | **South** | **$677,768** | 22.0% | 23.0% |

- The **West region** leads in absolute revenue ($855K), with the highest average order value ($403).
- The **South region** trails by $177K vs the West and has the lowest AOV ($300).
- The **North region** has the best margin rate (23.7%) despite not being the largest by revenue.

### Best & Worst Categories

| Rank | Category | Revenue | Share | Margin % |
|---|---|---|---|---|
| 1 | **Electronics** | **$1,669,113** | 54.2% | 23.3% |
| 2 | Sports | $580,859 | 18.9% | 23.4% |
| 3 | Home & Kitchen | $404,948 | 13.2% | 23.4% |
| 4 | Fashion | $266,418 | 8.7% | 22.9% |
| 5 | **Beauty** | **$157,648** | 5.1% | 23.4% |

- **Electronics is the dominant category**, accounting for over half of all revenue ($1.67M). It also has the highest AOV at $941.
- **Beauty is the smallest category** at just 5.1% of revenue, though it maintains healthy margins (23.4%).
- **Fashion has the lowest margin rate** (22.9%) among all categories.
- Customer ratings are fairly consistent across categories (3.69–3.76 out of 5), with Electronics scoring lowest.

### Channel Performance

| Channel | Revenue | Share | Margin % |
|---|---|---|---|
| Online | $1,625,707 | 52.8% | 24.6% |
| Store | $866,868 | 28.2% | 24.8% |
| **Marketplace** | **$586,411** | 19.0% | **17.6%** |

- **Marketplace is the critical concern.** It generates 19% of revenue but only **14% of total gross margin** due to its 17.6% margin rate — 7.2 percentage points below Store channel.
- Store channel actually has the best margin rate (24.8%), slightly edging out Online (24.6%).

### Customer Mix

| Type | Revenue | Orders | AOV |
|---|---|---|---|
| Returning | $2,069,121 | 5,885 | $351.59 |
| New | $1,009,865 | 2,923 | $345.49 |

- Returning customers account for **67% of revenue**, demonstrating strong customer retention and repeat purchase behavior.

---

## Charts

1. **[01_monthly_revenue_margin.png](01_monthly_revenue_margin.png)** — Monthly revenue bars with margin % line. Shows the Q4 holiday revenue surge and corresponding margin decline.
2. **[02_region_category_heatmap.png](02_region_category_heatmap.png)** — Revenue heatmap by region × category. Highlights where each category performs best geographically.
3. **[03_category_revenue_margin.png](03_category_revenue_margin.png)** — Category revenue (horizontal bars) vs gross margin % (dots). Electronics dominates revenue; all categories cluster around 23% margin.
4. **[04_channel_performance.png](04_channel_performance.png)** — Revenue share pie chart and margin % by channel. Highlights the Marketplace margin gap.

---

## Recommendations

### 1. Fix the Marketplace channel margin gap
The Marketplace channel is dragging down overall profitability with a 17.6% margin vs ~24.7% for Store/Online. Actions:
- Negotiate better terms with marketplace platforms or raise prices on marketplace listings by 5–7%.
- Shift low-margin SKUs away from marketplace to direct channels.
- Consider whether the 19% revenue contribution is worth the margin dilution; if margin cannot be improved, focus growth elsewhere.

### 2. Protect margins during Q4 peak
Revenue grows dramatically in Nov–Dec (+50% vs average months) but margins compress by ~1.5 percentage points due to discounting. Actions:
- Reduce discount depth on holiday promotions; test tiered offers that preserve margin on best-sellers.
- Use the Q4 traffic surge to push higher-margin add-ons and accessories, especially in Electronics.
- Launch early-season full-price promotions in October to smooth the peak and capture demand before competitors' deep discounts.

### 3. Invest in growth in the South region and Beauty/Fashion categories
The South region underperforms by ~$177K vs the West, and Beauty + Fashion combined represent only 13.8% of revenue. Actions:
- Targeted marketing and promotional investment in the South region to close the gap with other regions.
- Expand Beauty and Fashion assortments — they carry solid margins but are underpenetrated. Test new brands or product lines.
- Leverage returning customer base (67% of revenue) with personalized recommendations to cross-sell underrepresented categories.

---

## Method & Assumptions

- **Data source:** `retail_sales_2025.csv` (8,808 orders, Jan 1 – Dec 31, 2025)
- **Revenue** = line-item revenue (quantity × unit price × (1 - discount))
- **Gross margin %** = gross_margin / revenue at the line-item level, aggregated and re-calculated at group levels from summed values
- **Missing data:** 2,634 records (30%) missing customer `rating`; ratings analysis excluded missing values. All other fields were complete.
- **H1/H2 split:** H1 = Jan–Jun, H2 = Jul–Dec
- No adjustment for inflation or seasonality factors beyond what is shown in the raw data.
- All currency values are USD.
