# LinkedIn post

Does paying a high price for stocks mean lower returns later? 130 years of data says yes. 📊

Every financial plan assumes a return. Most use the long-run average, roughly 6–7% a year above inflation for US stocks. I tested whether market valuation (Robert Shiller's CAPE) should change that assumption.

🔬 H0: CAPE does not predict the next 10 years of real returns.
H1: higher CAPE predicts lower 10-year returns.

📉 Result (Shiller data, 1881–2013 start dates): the slope is clearly negative (HAC p < 0.001, R² 0.29). The tougher test: a forecast made in real time, fitted only on the past, still beat the historical average from 1911 on (out-of-sample R² +5.2%, Clark–West p = 0.03). I reject H0, with the caveat that there are only about 13 independent decades in the data.

💷 Why it matters for advisers: when the market was in its most expensive quarter, a plan built on the average overstated a £1m client's 10-year wealth by about £442k on average. CAPE was around 41 in late October 2026; at that level the model points to roughly 0% real a year. It is not a timing signal, but it is a reason to stress-test plans.

🎬 Film, notebook and write-up:
https://github.com/Awadhi-Sadi-Shemliwa/FINANCE/tree/main/cape-long-run-returns

Part of my MSc Data Science portfolio at City St George's, University of London. Not investment advice.

#Investing #WealthManagement #Finance #DataScience #Econometrics #Python #HypothesisTesting #MSc #London

---
Tagged pages: City St George's, University of London, Vanguard, BlackRock, Schroders, Hargreaves Lansdown, CFA Society of the UK
