# Full feature walkthrough

## First run and demonstration

Follow README startup commands. Open the frontend on 5173, API docs on 8000/docs. Start with the demo, which creates a separate synthetic dataset per demo session. The dark landing page has an animated projected 3D bar structure, orbital points and pointer-based camera parallax. The actual application has responsive navigation, a dark/light theme, loading and empty states, keyboard focus styles, and chart hover labels.

| Navigation item | What to demonstrate | Expected result |
|---|---|---|
| Overview | Choose Hyderabad, then reset | Different totals and charts; reset restores all rows |
| Data management | Upload CSV, map, validate, commit | Import receipt and new transaction rows |
| Data management | Reupload same rows | Duplicates shown; no duplicate insertion |
| Sales & financials | Compare monthly revenue and gross profit | Actual database-derived trends |
| Products & branches | Review product and branch charts | Rankings reflect filter |
| Customers | Read segments and run churn | Segments and model holdout metrics if enough history |
| Inventory | Enter product, branch, on-hand, lead days | Estimated demand and shortfall |
| Forecasting | Run 7/30/90 days | Actuals, future series and comparative errors |
| Decision center | Review evidence and next steps | Conditional signals from data, no invented cause |
| AI assistant | Ask about branches, products or forecast | Verified data returned, local mode or optional LLM |
| What-if lab | Price +10%, volume 0%, cost 0% | Revenue +10% in scenario; unit cost unchanged |
| Reports | Download all 3 formats | Actual downloadable PDF, Excel and CSV files |
| Workspace settings | Invite registered teammate as viewer | Viewer can read but cannot write transactions |

## Data template

The required fields are `date`, `order_id`, `product`, `quantity`, `unit_price`; optional `category`, `branch`, `customer_id`, `unit_cost`, `returned`. Dates use `YYYY-MM-DD` or Excel ISO-like dates. Use positive whole-number quantities, nonnegative monetary values with at most two decimal places, INR, and returned `0/1` or `yes/no`. Blank branch/category becomes Main/Uncategorized. Missing customer IDs are not counted as known customers. Missing cost becomes zero: import a complete cost column before treating gross profit as reliable. Returned order lines contribute zero revenue/cost/units but are included in order count, and an order with any return is counted in return rate. Taxes, discounts, partial refunds, operating expenses and net profit are not modeled. Use order IDs unique to your organization; merge repeated product lines in an order before importing.

Example:

```csv
date,order_id,product,category,branch,customer_id,quantity,unit_price,unit_cost,returned
2026-01-01,ORD-1,Widget,Accessories,Hyderabad,C-1,2,1000,600,0
2026-01-02,ORD-2,Widget,Accessories,Warangal,C-2,1,1000,600,0
```

For those two rows expected net sales = INR 3,000, gross profit = INR 1,200, orders = 2, known customers = 2, AOV = INR 1,500, gross margin = 40%. The `forecast_sample.csv` includes 180 days, sufficient for sales forecasts but not the churn model; use the demo for churn.

## Common troubleshooting

- **npm is not recognized**: install Node.js 22, restart VS Code. If npm.ps1 is blocked, use npm.cmd.
- **py is not recognized**: install Python 3.12 with the Python launcher, or use your Python executable in place of `py -3.12`.
- **Cannot connect to backend**: ensure backend terminal is open and `/api/health` responds on port 8000. Vite must be restarted if proxy settings change.
- **Port already in use**: close previous development processes or change the port plus matching Vite proxy target. The frontend uses 5173 and backend 8000.
- **No sales history**: start demo, or import your own data. Forecasting needs at least 56 calendar days and 28 active dates. Churn needs at least 270 days and both classes.
- **Profit too high**: check that unit cost is mapped and accurate.
- **API key error**: local assistant fallback is expected. Use an API account's valid model and key only if needed.
- **Database does not persist**: check that you are running from the same extracted copy and haven't removed the SQLite database or Docker volume.

## Interview presentation (suggested)

Explain the problem first: spreadsheet-heavy retail businesses lack timely decision support. Then show the data-to-decisions path: import → validation → database → KPIs → model evaluation → forecast → evidence-backed suggestions → downloadable report. Explain why SQL and Python calculate numbers rather than relying on an LLM. Show tenant isolation tests and describe which features are real, which are heuristic, and which are future production work. Do not claim accuracy, scalability, or compliance that has not been verified.
