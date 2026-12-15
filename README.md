# Coupon Cash Forecast

**Decision:** Should a cash desk use contractual dates alone, or adjust its weekly coupon cash forecast for call notices and settlement timing?

## Result preview

[Open the standalone interactive demo](https://rydham-analytics-previews-0100.vercel.app/coupon-cash-forecast/)

![Holdout coupon cash and forecast band above weekly errors for the contractual calendar and calibrated forecasts.](./preview.png)

Actual chart from the executed notebook. Across 78 holdout weeks, calibration cut weekly mean absolute error from $202,316 to $131,397.

**Start with [the executed Jupyter notebook](Coupon%20Cash%20Forecast.ipynb).** Its stored results and chart are visible without running Python. Re-run it with a different notice cutoff, posting buffer, portfolio scope, training windows, or target interval coverage.

Across 78 untouched weekly holdout windows, this synthetic test lowered mean absolute error from **$202,316.08** (contractual calendar) to **$133,008.05** (notice-adjusted forecasts) and **$131,396.80** (residual calibration). Bias, measured forecast minus realized, moved from **+$58,065.36** to **−$224.99**. The nominal 90% weekly band covered **93.59%** of observed windows. The base case suggests using known notice evidence and monitoring the residual cushion, not treating the band as a guarantee.

## What was generated and checked

- Grain: one synthetic issue × weekly as-of window; **24,000 issues × 260 weeks = 6,240,000** reproducible exposure observations (seed 41792). Window one starts 2021-12-27 and subsequent windows start seven days later. The generator processes the entire unique fact grid, not only weeks containing payments.
- Each observation updates scheduled eligibility, persistent call status, dated cash, notice availability, and simulated posting timing. Quarterly and semiannual phases vary by issue. Base audit: **311,887** scheduled coupons, **1,411** newly called on a coupon date, **598** late/missing notices, **55,618** paid coupons with a settlement delay.
- Cash is booked in integer cents. Weekend coupon dates roll into the next Monday; a further business-day posting delay can push cash into a later weekly window. Week-to-week aggregate cents are checked against independently summed row-level eligibility.
- The split is strictly chronological: parameters are calibrated only from the selected historical window before holdout week 183. Sensitivity examples compare policy changes on the same scope; a portfolio filter changes the evidence population and should not be read as a policy delta.
- Synthetic case study only. No customer data, prices, credit forecasts or real forecast history. No country holidays, taxes, cash advances, fixing errors, or bank cutoffs. Residual bands are empirical, not statistical guarantees.

## Run it

Requires Python 3, NumPy and Matplotlib; Jupyter is needed only for the interactive notebook environment.

```sh
python forecast.py
python forecast.py --cutoff 1 --buffer 2 --portfolio callable --training 104 --coverage .95
python verify.py
jupyter notebook "Coupon Cash Forecast.ipynb"
```

## Skills and evidence

| Skill | Inspect |
|---|---|
| Python, NumPy and synthetic data generation | [forecast.py](forecast.py): reproducible issue panel, payment schedule, business-week booking and conservation checks |
| Fixed-income cash forecasting and model validation | [Notebook](Coupon%20Cash%20Forecast.ipynb): date-ordered calibration, held-out MAE and bias, residual intervals, policy sensitivity and Matplotlib chart |
| UAT and reproducibility | [verify.py](verify.py): exact counts, forecast values, separate scope/policy cases, paired output and notebook checks |
