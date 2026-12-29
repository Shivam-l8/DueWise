# DueWise | Finance Intelligence
**Shivam Sangwan · Acadia University · Power BI portfolio extension**

DueWise is a Flask/SQLite capstone project for recurring payment detection and cash-flow planning. This portfolio extension turns the project's own fictional transaction records, recurring candidates and validation results into a five-page business intelligence report.

## Open the project

### Preview on macOS, Linux or Windows

Open `DueWise_Dashboard_Preview.html` in a regular browser. It is a self-contained, interactive design preview, not an export or screenshot from Power BI. Choose a page on the left; change month/category, review status, dataset, or the payment delay. The native report uses Power BI visuals instead of web charts.

### Open the editable Power BI report (Windows)

1. Extract the **entire ZIP** into one folder. Do not separate the `.Report` and `.SemanticModel` directories.
2. Use a current version of [Power BI Desktop](https://www.microsoft.com/en-us/download/details.aspx?id=58494) on Windows. Power BI Desktop runs on Windows, not natively on macOS.
3. If your version requires it, enable **Power BI Project (.pbip)** and **enhanced report format (PBIR)** features under File > Options and settings > Options > Preview features, then restart Desktop.
4. Open `DueWise.pbip`. The report references its local semantic model. If double-click is not associated, open `DueWise.Report/definition.pbir` directly from Desktop.
5. Select **Home > Refresh** so the embedded Power Query tables populate the import model. There are no credentials, live bank connections, or file path parameters. Inspect the five report tabs, Model view and Transform data > Advanced Editor.
6. If you prefer a single file, use File > Save as and choose Power BI Desktop file (`.pbix`) after verifying the project. Keep the PBIP version in version control.
7. If your version does not recognize the theme registration, import `DueWise-Evergreen.json` under View > Themes > Browse for themes.

**Verification boundary:** the underlying Python detector and reference forecast were executed and the figures reconciled. Every authored PBIR report field reference, relationship, JSON document and canvas placement was checked locally. The five reproducible verification checks also passed (see analytics/verify_portfolio.py). This environment is macOS without the Power BI Desktop engine, so native report loading, M refresh, DAX evaluation and final visual formatting still require a Windows Desktop check. No PBIX is claimed.

## Five pages

| Page | Business question | Skills encoded in the project |
| --- | --- | --- |
| Spend intelligence | What is driving purchase spending? | Power Query ETL, calendar and merchant/category dimensions, explicit DAX KPIs, category shares, latest-month MoM comparison, rolling 3-month average, cross-filtering, transaction-level detail |
| Recurring obligations | Which merchants exhibit recurring patterns and which bills are actually confirmed? | Evidence-based candidate aggregation, review status slicer, comparison of estimated versus confirmed commitments, categorization |
| Cash-flow scenario | Can changing paycheque timing cause a temporary shortfall? | Disconnected what-if parameter, daily running balance, iterative DAX (SUMX / MINX), date logic, scenario comparison, negative-balance days |
| Detector evaluation | Is DueWise better than exact matching on the labelled test data? | Micro-aggregated precision, recall and F1, error breakdown, dataset slicing, duplicate audit, metric interpretation and limitations |
| Import quality lab | Can a larger import pipeline reconcile every input row? | Reproducible synthetic data generation, SQL CTEs, ROW_NUMBER, LAG, batch-level reconciliation, data-quality measures and exception analysis |

## Model & transformation

The model is composed of 15 import tables and ten one-to-many relationships. The spending subject area uses a star schema. Recurring candidates share merchant and category dimensions. Evaluation is a separate fact/dataset dimensional structure. Forecast tables deliberately use disconnected dates and delay values: DAX evaluates dates and the selected delay without filtering planned movements out of the forecast.

- Calendar -> Transactions (date)
- Merchant -> Transactions (merchant key)
- Category -> Transactions (category key)
- Merchant -> Recurring (merchant key)
- Category -> Recurring (category key)
- Dataset -> Evaluation (dataset key)
- Delay Days, Forecast Dates, Plan Events, and Bills support the scenario and confirmed-bill views; they are not joined to history.

Transform data to inspect the M steps in Transactions: typed date/amount, trim/clean description, de-duplicate, index, convert signed amounts to integer cents, classify transaction kind, and join the source-derived normalized merchant/category/recurring lookup. Calendar is built with List.Dates. Reference data is embedded as #table expressions so the project is portable and does not expose banking data.

The source-derived lookup reproduces the demo snapshot, not a new universal text-normalization algorithm; extend the lookup and raw data before refreshing with additional merchants. CSVs in `data/` are transparent reference exports; they are not required to refresh the supplied embedded model. To build a production ETL, replace the embedded feed with an authorized DueWise export/database and refresh the mapping from the application's outputs.

## Data quality lab (separate from capstone evidence)

Run from the repository root: `python3 portfolio/power-bi/analytics/quality_lab.py`. It generates 1435 synthetic statement rows across 3 invented accounts and 36 batches. Python validates date, description, decimal amounts, currency, and account. SQLite ranks same-account/date/description/amount keys with ROW_NUMBER, aggregates dispositions with conditional sums, and computes MoM acceptance with LAG. It writes the deterministic aggregate CSVs imported in the quality subject area. The raw generated input exists in memory, not in the public repository.

Quality Month and Quality Account filter the Quality Batch and Quality Exceptions fact tables via four one-to-many relationships. The five-page report keeps this synthetic scaling exercise separate from the capstone's actual checks. No production generalization or real banking data is claimed.

**Reconciliation:** 1435 rows = 1269 accepted + 94 possible duplicates + 72 rejected. Acceptance: 88.4%. Reconciliation gap: zero. The code runs assertions on the disposition partition and unique accepted keys.

## Key measure logic

All financial calculation facts store signed integer cents or use the app's forecast engine. Measures display CAD.

- **Gross Spend** sums only purchase debits; income, refunds, transfers and card repayments are not gross purchases.
- **Recurring Spend Share** = historically detected recurring spend / gross spend. It does not mean all suggested amounts have been confirmed.
- **Latest MoM Change** compares the latest selected month to its prior month, even if only one month is selected; other slicers remain effective.
- **Rolling 3M Avg** averages up to three available calendar months, regenerating the prior-month context per point.
- **Scenario Balance** starts at $640 and accumulates planned movements; only the first paycheque moves by the selected 0–14 day delay. The baseline's date is unchanged. No selection defaults to seven days.
- **Days Below Zero** counts negative end-of-day balances, not the number of payment events.
- **Precision**, **Recall** and **F1** are computed from counts, not averaged percentages.

Full 70 named DAX measure definitions are already embedded in `DueWise.SemanticModel/model.bim`, grouped by display folder.

## Reconciliation checks (all fictional)

| Check | Expected |
| --- | ---: |
| History rows | 51 |
| Purchase rows | 50 |
| Gross spend (Apr–Sep 2026) | $1,791.38 |
| Detected recurring gross spend | $935.88 |
| Detected monthly patterns | 4 |
| Candidate monthly estimate | $155.98 |
| Demo confirmed monthly commitments | $779.98 |
| Baseline minimum | $640.00 |
| Delay 7 days: minimum | -$176.99 |
| Delay 7 days: first negative day | Dec 9, 2026 |
| Delay 7 days: days below zero | 5 |
| Baseline and delay 7 ending balance | $2,826.02 |
| Both evaluation datasets: known recurring series | 9 |
| DueWise pooled precision / recall / F1 | 77.8% / 77.8% / 77.8% |
| Exact-match pooled recall | 33.3% |
| Recall lift | +44.4 percentage points |

## Data lineage and limitations

- [DueWise public repository](https://github.com/Shivam-l8/DueWise), source snapshot commit SHA `4c8d73cfae88ed0e68474554775d365362cd0d58`. The transaction demo comes from `sample_data/sample_transactions.csv`, and labelled development evaluation from `sample_data/detection_evaluation.csv`.
- Extracted candidate logic was executed using the repository's `app/core.py`; the default seed logic comes from `app/workspace.py` and `app/planning.py`. The forecast uses the actual `app/forecast.py` compare function anchored to Dec 5, 2026.
- The second evaluation dataset's aggregate counts come from Shivam's `DueWise_Final_Report.pdf`, Table 2. Its underlying rows were not in the public repository. The 15 passing automated tests are the capstone's reported test result, not a fresh test run here.
- This is a small fictional sample, not an actual personal account, a production prediction model or evidence of performance on unseen bank data at scale. There are no real customer identifiers, credentials or balances.

## Recruiter demonstration (60–90 seconds)

1. Start on Spend Intelligence. Point to gross spending, recurring share and the monthly rolling trend. Filter to September, then click the Groceries category and inspect the underlying rows.
2. Move to Recurring Obligations. Show how the detector's four recurring patterns are not all accepted as future obligations; two await review. Contrast the candidate monthly estimate with confirmed commitments.
3. On Cash-flow Scenario, select 0 and then 7 days. Both cases end at the same balance, but delaying the first paycheque creates five negative days. This is a stronger analytical story than just showing closing balances.
4. On Detector Evaluation, select each dataset and explain precision, recall and F1. Explain the false positives, missed variable bills, and small sample size.
5. Open Import Quality Lab and explain why valid repeated transactions still require user review; show the SQL window function and zero reconciliation gap.
6. Open Model view and Transform data to show the fact/dimension tables, relationships, integer cents, M ETL and DAX measures. Be prepared to explain and modify them yourself before claiming proficiency.

## Suggested portfolio language (adapt after hands-on verification)

**DueWise | Finance BI & Cash-Flow Analytics — Power BI, DAX, Power Query, Python, SQLite**

- Extended a Flask/SQLite personal-finance capstone into a five-page BI report for spending trends, recurring obligations, scenario analysis and detector evaluation.
- Designed a dimensional semantic model and reusable DAX measures for purchase-only spend, monthly change, rolling averages, recurring share and precision/recall.
- Demonstrated a disconnected delay parameter to compare daily cash-flow scenarios and identify liquidity shortfalls despite equivalent ending balances.
- Validated report inputs and a fictional 30-day projection against the project's source code and documented capstone results.

Use these as a starting point after opening and checking the Power BI project; explain which portions were AI-assisted and what you personally tested.

## Re-run the verification

From the repository root, run `python3 portfolio/power-bi/analytics/verify_portfolio.py`. It independently checks spending, all 15 delay choices, detector counts, reproducible quality aggregates, report field bindings, model relationships, and report geometry. This is not Power BI engine validation.

## Microsoft format references

- [Power BI project report folder](https://learn.microsoft.com/power-bi/developer/projects/projects-report)
- [Power BI project semantic model folder](https://learn.microsoft.com/power-bi/developer/projects/projects-dataset)
- [Enhanced report format](https://learn.microsoft.com/power-bi/developer/embedded/projects-enhanced-report-format)
