# Power BI dashboard

**Data:** `finance_cape_dashboard.xlsx` (sheets: CAPE (monthly) and Forecasts (real-time, since 1911)), written from the notebook outputs. **Theme:** `pencil_on_paper_theme.json` (View → Themes → Browse for themes), matching the charts and the video.

## Build (Power BI Desktop or app.powerbi.com → Create → Excel)

1. Get data → Excel workbook → `finance_cape_dashboard.xlsx` → tick every sheet → Load.
2. Apply the theme. Page size 16:9, background #F6F3EC.
3. Visuals:
   * Scatter: CAPE[cape] on x, CAPE[fwd10] on y, legend CAPE[cape_band]
   * Line: Forecasts[date] on x; actual, cape_fc and mean_fc on y
   * Clustered column: CAPE[cape_band] by average fwd10
   * Cards: average of abs(err_mean_gbp) vs abs(err_cape_gbp) (projection error on a £1m portfolio)
   * Slicer: CAPE[decade]
4. Title text box: the project's one-line result from the README. Save as `dashboard.pbix` in this folder.
