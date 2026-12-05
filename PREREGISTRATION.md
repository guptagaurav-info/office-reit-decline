# Pre-registration: did remote work break office REITs, or was it rates?

Committed before any result was computed (daily build, 5 Dec 2026).

## Question
Listed US office landlords have fallen far behind other real estate since 2020. Two stories compete: a rate shock (long-lease, levered real estate reprices when yields rise) and a structural decline in office demand after remote work. If it is rates, office REITs should look like other REITs once market and bond exposure are accounted for, and should recover when yields stop rising. If it is structural, office should keep lagging after those controls.

## Data (real, public, checksum-pinned)
defeatbeta Yahoo Finance mirror on Hugging Face (ODC-BY): `stock_prices.parquet` (sha256 ef14bb75…), `stock_dividend_events.parquet` (ce90a534…), `stock_profile.parquet` (62df8339…; industry, country), `daily_treasury_yield.parquet` (b6bb1422…).

## Construction
- Weekly total returns, last close of the week to the next, plus dividends with ex-date in the week; weekly moves beyond ±60% and prices below $1 dropped as bad prints.
- Office basket: US companies in industry "REIT-Office", each week the 20 with the highest median daily dollar volume over the previous 13 weeks, equal weight.
- Other equity REITs: industries REIT-Industrial, -Residential, -Retail, -Healthcare Facilities, -Specialty; top 50 by the same rule, equal weight.
- Spread = office − other.
- Factors: SPY total return; BOND = 10-year par Treasury return, y/52 − 8 × Δy.
- Eras fixed in advance: A Jan 2010 – Feb 2020; B Mar 2020 – Dec 2021 (pandemic, remote work, near-zero rates); C Jan 2022 – Nov 2026 (rate shock). Recovery window R: Nov 2023 – Nov 2026 (after the 10-year yield's October 2023 peak).

## Model
Return = a + b_m·SPY + b_b·BOND + e, by era, Newey-West errors (4 lags); alpha reported annualised (×52).

## Hypotheses
- H1 (structural decline): office alpha after February 2020 (eras B and C together) is lower than in era A, t of the difference < −2.
- H2 (persistent underperformance vs peers): the spread's alpha is negative with t < −2 in both era B and era C.
- H3 (rate story): in era C, office's bond beta exceeds other REITs' (spread bond beta, t > 2).
- H4 (recovery): in window R, the spread's alpha is positive, t > 2.

## Also reported (descriptive)
Growth of $1, drawdowns and dividend yields by basket; number of names; full-sample betas; robustness with 4-week returns.

## What would change the conclusion
If H1 and H2 fail and H3 holds, the office decline is mostly a rate story. If H1/H2 hold and H4 fails, the evidence favours a structural decline. Any change after results will be listed in the README as a deviation.

## Known bias
The mirror lists companies trading today, so office REITs that were taken private, merged or delisted (often the weakest) are missing. This biases the office basket upward; any measured decline is likely understated.
