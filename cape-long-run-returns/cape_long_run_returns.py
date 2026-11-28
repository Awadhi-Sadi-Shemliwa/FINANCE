# %% [markdown]
# # Priced In: does market valuation (CAPE) predict the next 10 years of returns?
#
# **Business problem.** Wealth managers, pension trustees and financial planners must assume an expected return when they
# tell a client how much their portfolio will be worth in ten years, or how much to save. Most plans use a fixed long-run average
# (US stocks have returned roughly 6–7% a year above inflation since 1871). But when the market is expensive, is that assumption too rosy?
#
# The **Shiller CAPE** (cyclically adjusted price-to-earnings: price divided by the average of the last 10 years of inflation-adjusted
# earnings) is the best-known valuation gauge. Campbell & Shiller (1998) argued it forecasts long-run returns; Welch & Goyal (2008)
# showed many such predictors fail *out of sample*. This project tests the claim the way an adviser would actually use it.
#
# **Hypotheses**
# * **H0:** CAPE has no power to predict the following 10-year real return (slope = 0, and a CAPE forecast is no better than the historical average).
# * **H1:** Higher CAPE predicts lower 10-year real returns, and beats the historical average out of sample.
#
# α = 0.05. Because 10-year returns starting in neighbouring months overlap almost completely, ordinary standard errors would be
# badly overconfident; we use three defences (HAC standard errors, a block bootstrap, and non-overlapping decades).

# %%
import json
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
from scipy import stats
import vizstyle as vs
vs.apply()
rng = np.random.default_rng(3)

# %% [markdown]
# ## 1. Data
# Robert Shiller's monthly S&P 500 data (1871–2023), as packaged by the open [datasets/s-and-p-500](https://github.com/datasets/s-and-p-500)
# project (ODC-PDDL): real (inflation-adjusted) price, real dividends and CAPE (`PE10`).

# %%
raw = pd.read_csv("data/shiller_sp500_monthly.csv", parse_dates=["Date"])
d = raw[(raw["Real Price"] > 0) & (raw["Real Dividend"] > 0)][["Date", "Real Price", "Real Dividend", "PE10"]].copy()
d.columns = ["date", "rp", "rd", "cape"]
d = d.set_index("date")
print(d.index.min().date(), "to", d.index.max().date(), len(d), "months")
assert d.index.to_series().diff().dropna().dt.days.between(28, 31).all()

# %% [markdown]
# ### Building the target: annualised real total return over the next 10 years
# Monthly real total return = (next month's real price + one month of real dividend) / this month's real price.
# Compounding 120 of these gives the 10-year return, which we annualise.

# %%
d["r_m"] = (d.rp.shift(-1) + d.rd / 12) / d.rp
d["growth_10y"] = d.r_m[::-1].rolling(120).apply(np.prod, raw=True)[::-1]
d["fwd10"] = d.growth_10y ** (1 / 10) - 1
d.loc[d.index > d.index[-121], "fwd10"] = np.nan
s = d[(d.cape > 0)].dropna(subset=["fwd10"]).copy()
s["log_cape"] = np.log(s.cape)
print(len(s), "months with CAPE and a known 10-year future,", s.index.min().date(), "to", s.index.max().date())
print(f"Average 10-year real return: {s.fwd10.mean():.2%}")

# %%
fig, ax = plt.subplots(figsize=(7.5, 4.6))
sc = ax.scatter(s.cape, s.fwd10, c=s.index.year, cmap="Blues", s=6, alpha=0.8)
xs = np.linspace(s.cape.min(), s.cape.max(), 100)
fit = sm.OLS(s.fwd10, sm.add_constant(s.log_cape)).fit()
ax.plot(xs, fit.params.iloc[0] + fit.params.iloc[1] * np.log(xs), color=vs.ORANGE, lw=2, label="Fitted: return vs log(CAPE)")
ax.axhline(0, color=vs.INK2, lw=0.8)
ax.set_xlabel("CAPE when you invest"); ax.set_ylabel("Real return a year, next 10 years")
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}"); ax.legend(loc="upper right")
cb = plt.colorbar(sc, ax=ax, pad=0.01); cb.set_label("Start year")
ax.set_title("Buy expensive, earn less: CAPE vs the next decade (1881-2013 starts)")
plt.savefig("figures/01_cape_vs_next_10y.png"); plt.show()

# %% [markdown]
# ## 2. Test 1: in-sample slope with three kinds of honest standard errors

# %%
X = sm.add_constant(s[["log_cape"]]); y = s.fwd10
hac = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 120})
beta = hac.params["log_cape"]; p_hac = stats.norm.cdf(hac.tvalues["log_cape"])  # one-sided: beta < 0
# Moving-block bootstrap with 10-year blocks
n, L = len(s), 120; betas = []
arr_x, arr_y = s.log_cape.to_numpy(), y.to_numpy()
for _ in range(2000):
    starts = rng.integers(0, n - L, int(np.ceil(n / L)))
    idx = np.concatenate([np.arange(st, st + L) for st in starts])[:n]
    betas.append(np.polyfit(arr_x[idx], arr_y[idx], 1)[0])
betas = np.array(betas); ci_boot = np.percentile(betas, [2.5, 97.5]); p_boot = (betas >= 0).mean()
# Non-overlapping decades: for each of the 120 possible starting months, use every 10th year; report the median result
nonover = []
for off in range(120):
    sub = s.iloc[off::120]
    r = stats.linregress(sub.log_cape, sub.fwd10); nonover.append((r.slope, r.pvalue / 2 if r.slope < 0 else 1 - r.pvalue / 2, len(sub)))
nonover = pd.DataFrame(nonover, columns=["slope", "p_one_sided", "n"])
print(f"Slope on log(CAPE): {beta:.4f}  (HAC one-sided p = {p_hac:.2e}); R^2 = {hac.rsquared:.2f}")
print(f"Block bootstrap 95% CI: {ci_boot[0]:.4f} to {ci_boot[1]:.4f}; share of bootstrap slopes >= 0: {p_boot:.4f}")
print(f"Non-overlapping decades (n={int(nonover.n.median())} each): median slope {nonover.slope.median():.4f}, "
      f"significant at 5% in {(nonover.p_one_sided < 0.05).mean():.0%} of the 120 versions")
print(f"Meaning: if CAPE doubles, expected 10-year real return changes by {beta*np.log(2):.1%} a year.")

# %% [markdown]
# ## 3. Test 2: the adviser's test, out of sample
# At each month from 1911, we pretend we are standing there with only the data available then:
# the model is fitted only on 10-year periods that had *already finished*. We compare its forecast with the simple alternative an
# adviser would otherwise use, the historical average of finished 10-year returns.
#
# * **Out-of-sample R²** (Campbell & Thompson, 2008): positive means CAPE beat the historical average.
# * **Clark–West test** (Clark & West, 2007) of H0: the CAPE model is no better than the historical average, with HAC standard errors.

# %%
dates = s.index; preds = []
for i, t in enumerate(dates):
    if t < pd.Timestamp("1911-01-01"):
        continue
    known = s[s.index <= t - pd.DateOffset(months=120)]
    if len(known) < 240:
        continue
    b1, b0 = np.polyfit(known.log_cape, known.fwd10, 1)
    preds.append((t, b0 + b1 * s.log_cape.iloc[i], known.fwd10.mean(), s.fwd10.iloc[i]))
oos = pd.DataFrame(preds, columns=["date", "cape_fc", "mean_fc", "actual"]).set_index("date")
e_m, e_c = oos.actual - oos.mean_fc, oos.actual - oos.cape_fc
r2_oos = 1 - (e_c ** 2).sum() / (e_m ** 2).sum()
f = e_m ** 2 - (e_c ** 2 - (oos.mean_fc - oos.cape_fc) ** 2)
cw = sm.OLS(f.to_numpy(), np.ones(len(f))).fit(cov_type="HAC", cov_kwds={"maxlags": 120})
p_cw = 1 - stats.norm.cdf(cw.tvalues[0])
print(f"{len(oos)} monthly out-of-sample forecasts, {oos.index.min().date()} to {oos.index.max().date()}")
print(f"Out-of-sample R^2 = {r2_oos:.1%};  Clark-West one-sided p = {p_cw:.4f}")

# %% [markdown]
# ## 4. Decision on the hypothesis

# %%
reject = (p_hac < 0.05) and (ci_boot[1] < 0) and (r2_oos > 0) and (p_cw < 0.05)
print("DECISION:", "Reject H0 - CAPE predicts 10-year real returns, in sample and out of sample." if reject else
      "Fail to reject H0 on at least one test - see the table above.")

# %% [markdown]
# ## 5. From model to money: the cost of a wrong return assumption
# Take a client with **£1m** invested for ten years. Each month from 1911, the adviser projects the end value using either the historical
# average return or the CAPE forecast; we then compare with what actually happened.

# %%
W = 1_000_000
proj_err_mean = (W * (1 + oos.mean_fc) ** 10 - W * (1 + oos.actual) ** 10)
proj_err_cape = (W * (1 + oos.cape_fc) ** 10 - W * (1 + oos.actual) ** 10)
expensive = s.cape.reindex(oos.index) > s.cape.reindex(oos.index).quantile(0.75)
impact = dict(mae_mean_gbp=proj_err_mean.abs().mean(), mae_cape_gbp=proj_err_cape.abs().mean(),
              mae_reduction_pct=1 - proj_err_cape.abs().mean() / proj_err_mean.abs().mean(),
              overstatement_when_expensive_mean_gbp=proj_err_mean[expensive].mean(),
              overstatement_when_expensive_cape_gbp=proj_err_cape[expensive].mean())
latest = d[d.cape > 0].iloc[-1]
b1, b0 = np.polyfit(s.log_cape, s.fwd10, 1)
impact.update(latest_date=str(latest.name.date()), latest_cape=float(latest.cape), implied_10y_real=float(b0 + b1 * np.log(latest.cape)),
              hist_avg=float(s.fwd10.mean()))
# Today: the S&P 500 CAPE closed 28 Oct 2026 at about 41 (The Motley Fool, widely reported). This dataset stops in 2023, so we plug it in by hand.
impact.update(today_cape=41.0, implied_10y_real_today=float(b0 + b1 * np.log(41.0)))
pd.Series(impact)

# %%
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(oos.index, oos.actual, color=vs.INK, lw=1.2, label="What actually happened")
ax.plot(oos.index, oos.mean_fc, color=vs.GREY, lw=2, ls="--", label="Plan using historical average")
ax.plot(oos.index, oos.cape_fc, color=vs.ORANGE, lw=2, label="Plan using CAPE (real-time)")
ax.axhline(0, color=vs.INK2, lw=0.8); ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
ax.set_ylabel("Real return a year, next 10 years"); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
ax.set_title("Real-time forecasts: CAPE tracked the boom-and-bust decades the average missed")
plt.savefig("figures/02_out_of_sample_forecasts.png"); plt.show()

# %% [markdown]
# **Reading for the business:**
# * The historical average is a poor planning number at extremes: when the market was in its most expensive quarter, plans built on the
#   average overstated a £1m client's ten-year wealth on average by the amount above; the CAPE-based plan cut that error.
# * For an adviser this is about **suitability and expectations**, not market timing: use valuation-aware return assumptions in
#   cash-flow plans and pension contribution advice, and stress-test plans against a low-return decade when CAPE is high.
# * It is **not** a trading signal: CAPE says little about the next year, and markets can stay expensive for a long time.
#
# ## 6. Limitations
# * **Few independent observations.** 1881–2013 contains only about 13 non-overlapping decades.
# * **Structural change.** Accounting rules, buybacks vs dividends and higher profit margins may have raised the "normal" CAPE level
#   (Siegel, 2016), which would bias forecasts downward in recent decades.
# * **US only, large caps only, before fees and taxes.** Survivorship: the US was history's most successful market.
# * **Data ends in 2023** for dividends, so the latest forecast uses the September 2023 CAPE.
#
# ## References
# * Campbell, J. Y., & Shiller, R. J. (1998). Valuation ratios and the long-run stock market outlook. *Journal of Portfolio Management*, 24(2), 11–26.
# * Welch, I., & Goyal, A. (2008). A comprehensive look at the empirical performance of equity premium prediction. *Review of Financial Studies*, 21(4), 1455–1508.
# * Campbell, J. Y., & Thompson, S. B. (2008). Predicting excess stock returns out of sample: Can anything beat the historical average? *Review of Financial Studies*, 21(4), 1509–1531.
# * Clark, T. E., & West, K. D. (2007). Approximately normal tests for equal predictive accuracy in nested models. *Journal of Econometrics*, 138(1), 291–311.
# * Siegel, J. J. (2016). The Shiller CAPE ratio: A new look. *Financial Analysts Journal*, 72(3), 41–50.

# %%
out = dict(n=int(len(s)), beta=float(beta), r2=float(hac.rsquared), p_hac=float(p_hac), ci_boot=[float(c) for c in ci_boot], p_boot=float(p_boot),
           nonover_median_slope=float(nonover.slope.median()), nonover_sig_share=float((nonover.p_one_sided < 0.05).mean()),
           r2_oos=float(r2_oos), p_cw=float(p_cw), n_oos=int(len(oos)), reject=bool(reject), impact={k: (float(v) if not isinstance(v, str) else v) for k, v in impact.items()})
json.dump(out, open("results.json", "w"), indent=2)
oos.assign(cape=s.cape.reindex(oos.index), err_mean_gbp=proj_err_mean, err_cape_gbp=proj_err_cape).to_csv("data/oos_forecasts.csv")
s[["cape", "fwd10"]].to_csv("data/cape_and_forward_returns.csv")
print(json.dumps(out, indent=1))
