# Architecture

```mermaid
flowchart LR
  A["Prices, dividends, profiles, Treasury par curve (sha256 pinned)"] --> B["Weekly total returns, US equity REITs"]
  B --> C["Office REITs: 20 most traded, equal weight"]
  B --> D["Other equity REITs: 50 most traded, equal weight"]
  A --> E["Factors: S&P 500 and 10-year Treasury return"]
  C --> F["Alpha and Treasury beta by period: 2010-Feb 2020, Mar 2020-2021, 2022-2026"]
  D --> F
  E --> F
  F --> G["Office minus other REITs, and recovery since the Oct 2023 yield peak"]
  G --> H["Verdict: four tests fixed in advance"]
```

- `ord/ingest.py` downloads and checks the four mirror files.
- `ord/panel.py` builds weekly total returns, liquidity-ranked baskets, factors and dividend yields.
- `ord/pipeline.py` runs the pre-registered tests and writes `reports/metrics.json`, `reports/weekly.csv` and the figures.
