# Did remote work break office REITs, or was it rates? US office landlords, 2010–2026

Listed US office landlords have fallen far behind other real estate since 2020. Two explanations compete: a rate shock, in which long-lease, levered property reprices as yields rise, and a structural fall in office demand after remote work. This project separates them on weekly total returns of the 20 most traded US office REITs and the 50 most traded other equity REITs, January 2010 to November 2026, after controlling for the stock market and the 10-year Treasury. The design and pass marks were committed before any result (`PREREGISTRATION.md`, first commit).

## Results

- **Office collapsed against its peers.** Since February 2020, office REITs lost 43% (total return) while other equity REITs gained 47% and the S&P 500 171%. Office's largest fall from peak in 2022–2026 was 58%.
- **It was not a rate story.** Office's beta to the 10-year Treasury was no higher than other REITs': 0.75 vs 0.83 in 2022–2026 (spread −0.09, t = −0.4). Rates hit all REITs; they do not explain why office fell further.
- **The office-specific gap is large but noisy.** After market and Treasury exposure, office lagged other REITs by 13.5% a year in 2020–2021 (t = −1.2) and 12.7% a year in 2022–2026 (t = −1.5); 13.4% a year since March 2020 combined (t = −1.9). It had lagged by 3.1% a year before 2020 too (t = −1.5).
- **No recovery after yields peaked.** Since November 2023, office returned 20% against 49% for other REITs and 84% for the S&P 500; the office spread's alpha was −13.7% a year (t = −1.6).

Pre-registered hypotheses: **H1** office alpha falls after Feb 2020, t < −2: **rejected** (−13.3 pts a year, t = −1.4). **H2** office lags other REITs in both post-2020 eras, t < −2 each: **rejected** (t = −1.2, −1.5). **H3** office more rate-sensitive than other REITs in 2022–26, t > 2: **rejected** (t = −0.4). **H4** office recovers after the Oct 2023 yield peak, t > 2: **rejected** (alpha −13.7%, t = −1.6). None of the four tests passes: the rate story is contradicted, and the structural gap is economically large but does not clear the statistical bar with weekly data.

![Growth of $1](reports/figures/growth.png)

![Office minus other REITs, alpha by period](reports/figures/spread_alpha.png)

![Treasury beta by period](reports/figures/bond_beta.png)

## The commercial case

| Element | What it is |
|---|---|
| Who pays | CRE lenders and CMBS investors, real estate credit committees, REIT allocators, bank risk teams |
| The problem | Office stress is often attributed to rates, implying recovery when rates fall; the market data say office-specific weakness persisted after yields peaked |
| The product | A property-type decomposition monitor: rate beta, market beta and residual alpha by property type and period, refreshed weekly from listed REITs |
| Proof | 882 weeks, 2010–2026; design fixed in advance; rate sensitivity separated from property-type drift |
| Pricing logic | Illustrative: a $100m office-heavy REIT sleeve trailed an equal-risk sleeve of other REITs by roughly $13m a year since 2020; $30–60k a year per team |
| Adoption risk | Listed REITs are noisy and survivorship-biased; private marks lag |
| KPI | Lead time between listed property-type alpha turning and private-market mark changes |

## Method

1. Data: the defeatbeta mirror's prices, dividends, company profiles and Treasury par curve, checksum-pinned (`make ingest`).
2. Weekly total returns (last close of each week, plus dividends with ex-date in the week); weekly moves beyond ±60% and prices below $1 dropped.
3. Office basket: 20 most traded US office REITs each week (13-week median dollar volume, past only), equal weight. Other: 50 most traded industrial, residential, retail, healthcare and specialty REITs.
4. Factors: SPY; 10-year par Treasury return y/52 − 8·Δy.
5. Regressions by period with Newey-West errors (4 lags); post-2020 change tested with a dummy and interactions; robustness on 4-week returns.

No deviations from the pre-registration. Robustness (4-week returns): office minus other alpha −5.3% a year in 2020–21 (t = −0.6) and −14.8% in 2022–26 (t = −1.9).

```mermaid
flowchart LR
  A["Prices, dividends, profiles, Treasury par curve (sha256 pinned)"] --> B["Weekly total returns, US equity REITs"]
  B --> C["Office REITs: 20 most traded"]
  B --> D["Other equity REITs: 50 most traded"]
  A --> E["Factors: S&P 500 and 10-year Treasury"]
  C --> F["Alpha and Treasury beta by period"]
  D --> F
  E --> F
  F --> G["Office minus other, and recovery since Oct 2023"]
  G --> H["Verdict: four tests fixed in advance"]
```

## Run it

```
pip install -r requirements.txt
make ingest
make run
make test
```

## Limits

- Survivorship: office REITs that were taken private, merged or delisted are missing, so the office basket is biased upward; the measured decline is likely understated.
- Listed REITs are a noisy proxy for property values; weekly volatility limits statistical power.
- Equal weighting gives small office landlords the same weight as large ones.

## Sources

- defeatbeta Yahoo Finance mirror (prices, dividends, profiles, Treasury par curve): huggingface.co/datasets/defeatbeta/yahoo-finance-data, ODC-BY.
- Gupta, A., Mittal, V. and Van Nieuwerburgh, S. (2022). "Work From Home and the Office Real Estate Apocalypse." NBER Working Paper 30526.
- Newey, W. K. and West, K. D. (1987). *Econometrica* 55(3), 703–708.

Independent research on public data, not investment advice. Analysis, code, charts and text were produced with AI assistance and reviewed by the author.
