# Priced In: does market valuation (CAPE) predict the next 10 years of returns?

**Result:** across 1881–2013, a higher Shiller CAPE predicted a lower 10-year real return, and a forecast made in real time (using only past data) beat the
historical average out of sample. With today's CAPE around 41, a plan that assumes the long-run ~6–7% real return looks optimistic.

![CAPE vs next decade](figures/01_cape_vs_next_10y.png)

🎬 **Video:** [cape-long-run-returns.mp4](video/cape-long-run-returns.mp4) · 📊 **Power BI:** [`powerbi/`](powerbi/) · 📓 **Notebook:** [cape_long_run_returns.ipynb](cape_long_run_returns.ipynb)

## The business problem

Wealth managers, pension trustees and planners must assume an expected return when they project a client's portfolio or set contribution levels.
Most use a fixed long-run average. If valuation predicts returns, plans written when markets are expensive overstate future wealth, a suitability problem
and a client-expectations problem. Campbell & Shiller (1998) argued CAPE forecasts long-run returns; Welch & Goyal (2008) showed many predictors fail out of sample.

## Hypotheses (α = 0.05, one-sided)

* **H0:** CAPE has no power to predict the following 10-year real return (slope = 0, and a CAPE forecast is no better than the historical average).
* **H1:** Higher CAPE predicts lower 10-year real returns, and beats the historical average out of sample.

## Data

Robert Shiller's monthly S&P 500 data (real price, real dividends, CAPE), as packaged by [datasets/s-and-p-500](https://github.com/datasets/s-and-p-500) (ODC-PDDL).
The target is the annualised real total return over the next 120 months. 1,590 monthly observations, 1881–2013 start dates.

## Results

Ten-year returns starting in neighbouring months overlap almost completely, so naive standard errors are far too confident. Three defences:

| Test | Result |
|---|---|
| Slope on log(CAPE), Newey–West HAC (120 lags) | **-0.071**, one-sided p < 0.001, R² = 0.29 |
| Moving-block bootstrap (10-year blocks) | 95% CI -0.107 to -0.050 (never crosses zero) |
| Non-overlapping decades (120 versions, ~13 points each) | median slope -0.066; significant in 55% of versions |
| **Real-time, out of sample since 1911** (1,230 forecasts) | out-of-sample R² **+5.2%**; Clark–West p = **0.031** |

**Decision: reject H0.** In plain terms: if CAPE doubles, expected 10-year real return falls by about 4.9% a year. The evidence is strong in sample
and moderate out of sample, and the non-overlapping test is only significant in about half of its versions, which is what ~13 independent decades allow.

![Out-of-sample forecasts](figures/02_out_of_sample_forecasts.png)

## From model impact to business impact

A client has **£1m** invested for ten years. Each month since 1911 the adviser projects the end value with either the historical average or the real-time CAPE forecast:

| | Historical average plan | CAPE-based plan |
|---|---:|---:|
| Mean absolute error in projected 10-year wealth | £950k | **£898k** (5.5% smaller) |
| Average error when the market was in its most expensive quarter | **overstated by £442k** | understated by £262k |

* Planning with the average is most wrong exactly when markets are expensive. CAPE corrects the direction, but in expensive markets it over-corrects (too pessimistic), so a
  sensible plan blends the two and stress-tests a low-return decade.
* **Today:** the dataset ends in 2023 (CAPE 29.9, implied 1.9% real a year). CAPE was about 41 in late October 2026 (widely reported);
  the fitted model implies roughly 0% real a year at that level, against a 6.6% historical average. That is an extrapolation near the edge of the data, not a forecast to bet on.
* It is **not** a trading signal: CAPE says little about the next year.

## Limitations

* About 13 independent decades; overlapping data inflate apparent precision.
* Structural change (buybacks, accounting, margins) may have lifted the "normal" CAPE (Siegel, 2016).
* US large caps only, before fees and taxes; the US was history's most successful market.

## References

* Campbell, J. Y., & Shiller, R. J. (1998). Valuation ratios and the long-run stock market outlook. *Journal of Portfolio Management*, 24(2), 11–26.
* Welch, I., & Goyal, A. (2008). A comprehensive look at the empirical performance of equity premium prediction. *Review of Financial Studies*, 21(4), 1455–1508.
* Campbell, J. Y., & Thompson, S. B. (2008). Predicting excess stock returns out of sample: Can anything beat the historical average? *Review of Financial Studies*, 21(4), 1509–1531.
* Clark, T. E., & West, K. D. (2007). Approximately normal tests for equal predictive accuracy in nested models. *Journal of Econometrics*, 138(1), 291–311.
* Siegel, J. J. (2016). The Shiller CAPE ratio: A new look. *Financial Analysts Journal*, 72(3), 41–50.

## Repository layout

| Path | What it is |
|---|---|
| `cape_long_run_returns.ipynb` | The full analysis, executed, with every output |
| `cape_long_run_returns.py` | The same notebook as a plain Python script (jupytext percent format) |
| `figures/` | Charts used in this README |
| `data/` | Processed data the notebook writes and the Shiller monthly file (ODC-PDDL) |
| `powerbi/` | Power BI dashboard: data tables, screenshots and a build guide |
| `video/` | A 46-second explainer film of the result |
| `results.json` | Every number quoted in this README, written by the notebook |

## Reproduce

```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute cape_long_run_returns.ipynb --output cape_long_run_returns.ipynb
```
