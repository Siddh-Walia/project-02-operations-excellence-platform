# Project Work Log

## Business Process Automation & Data Quality

**Internal concept name:** Enterprise Operations Excellence Platform  
**Repository:** https://github.com/Siddh-Walia/project-02-operations-excellence-platform  
**Portfolio website:** https://siddh-walia.github.io/  
**Work log prepared:** 11 December 2026  
**Purpose:** A durable narrative and handover record so the project can be resumed from its actual state even if the original conversation is unavailable.

> **How to use this log:** Read the project brief and current-state sections first when resuming work. Treat status labels literally. “Complete” means there is evidence of implementation or a successful test in the project history; “pending” means it has not yet been completed or confirmed. Do not treat a proposed mapping, planned task, or assistant suggestion as user-executed work.

---

# 1. The story of the project

The project began as a portfolio case study intended to demonstrate practical capability across business analysis, business operations, process improvement, data quality, reporting, and business intelligence. The aim was not to build a large software product. The aim was to create a credible, reproducible example of how an analyst can take a substantial public dataset, understand its structure and limitations, define quality controls, prepare it consistently, query it, and turn it into useful management reporting.

The working title became **Business Process Automation & Data Quality**. The wider concept was described as an **Enterprise Operations Excellence Platform**. The project is intended to support applications for roles such as IT Business Analyst, Business Operations or Process Improvement Analyst, BI/Reporting Analyst, Data Analyst, Solutions or Implementation Analyst, and technology or management consulting roles. It is designed to be understandable to employers in Japan, including technology companies, traditional enterprises, multinational firms, and consulting firms.

A key design constraint was to keep the scope realistic. The work should show disciplined analysis and a repeatable data process, not pretend to be an enterprise system deployed in a real company. There should be no invented savings, SLA improvements, implementation results, or operational impact. It should not claim that public procurement records represent the internal operations of a real employer.

The first implementation language is English. Japanese localisation is planned later, with equivalent functionality and structure. Code identifiers, data keys, and technical names should remain stable while user-facing text is translated.

The project has two important publication destinations:

- **GitHub** is the permanent source repository for code, SQL, tests, documentation, and permitted example data or data-acquisition instructions.
- **The portfolio website** is the public presentation layer. It should explain the problem, approach, data limitations, process, findings, dashboard, and links to reproducible project materials.

The developer’s laptop is temporary and may be wiped before the job search in Tokyo. Therefore, no essential project asset should exist only on the laptop when the project is considered finished. GitHub and the public portfolio must contain or link to all permitted essential deliverables. A file saved in VS Code is not published. `git add` stages a file; a successful commit and push publish it to the repository.

# 2. Project scope and principles

## 2.1 What the project is intended to demonstrate

1. Public-data acquisition and source tracking.
2. Data profiling and an evidence-based understanding of completeness and anomalies.
3. Explicit, documented data-quality rules.
4. Repeatable ingestion and non-destructive transformation.
5. Automated tests for important transformation and validation behaviour.
6. A structured database and SQL analysis.
7. A Power BI dashboard that answers concrete questions rather than merely displaying attractive charts.
8. Evidence-based findings, limitations, and recommendations.
9. Clear technical and business documentation.
10. Public presentation through GitHub and the portfolio website.

## 2.2 Scope boundaries

The agreed scope does **not** include a full workflow-management application, approval or ticketing functionality, authentication, cloud infrastructure, APIs or live integrations, real-time processing, machine learning, or multiple disconnected dashboards. Power BI is the primary dashboard tool. Streamlit is not part of the agreed solution.

Do not add frameworks or tools merely because they are fashionable. Any expansion should be justified by the project’s career objectives and should not dilute the core deliverables.

## 2.3 Integrity rules

- Use independent public data and, where useful, clearly labelled synthetic examples.
- Do not use confidential employer information, internal documents, or non-public company data.
- Do not claim production deployment or measured business savings that did not occur.
- Do not interpret a missing value as an error without understanding the field’s meaning.
- Do not delete duplicates, impute values, or overwrite source fields without a defensible rule and evidence.
- Do not publish raw or processed data until the dataset licence, source attribution, redistribution conditions, and file size have been reviewed.
- Preserve the original Japanese supplier names and corporate identifiers. English display names belong in a separate reference table.

# 3. Data source and dataset inventory

The selected source is the **LoreaTec Japan Public Procurement & Company Open Data** dataset hosted on Hugging Face:

https://huggingface.co/datasets/loreatec/japan-procurement-open-data

Seven CSV files were downloaded and placed under `English/data/raw/` with these exact filenames:

| File | Rows | Columns |
|---|---:|---:|
| `awards.csv` | 310,957 | 9 |
| `award_series.csv` | 42,370 | 21 |
| `awards_with_series.csv` | 183,784 | 14 |
| `company_events.csv` | 88,485 | 13 |
| `licenses.csv` | 132,488 | 7 |
| `programme_contracts.csv` | 196,696 | 11 |
| `programme_payees.csv` | 148,679 | 15 |
| **Total** | **1,103,459** | **90** |

The project therefore started with more than one million records spread across seven related datasets. The source data includes procurement awards, procurement programme information, payees, company events, licences, and related award-series data.

## 3.1 Licence and publication caution

The dataset was understood to be derived under CC BY 4.0, with additional source and underlying-data considerations involving Japanese public-sector data and sources such as gBizINFO/METI and the National Tax Agency. This is **not** a completed legal review. The exact dataset licence, upstream source terms, required attribution, and redistribution conditions must be checked before any raw or processed CSV is committed to GitHub or republished elsewhere.

Until that review is completed, keep full raw files local and use a permitted sample or source-acquisition instructions for public reproducibility if necessary. A public source URL does not automatically mean every redistributed file or transformation is free of conditions.

# 4. Repository layout and local environment

The known project structure is:

```text
project-02-operations-excellence-platform/
└── English/
    ├── README.md
    ├── data/
    │   ├── raw/
    │   ├── processed/
    │   ├── exceptions/
    │   └── reference/
    ├── src/
    │   ├── ingestion/
    │   ├── data_quality/
    │   ├── transformation/
    │   ├── database/
    │   └── reporting/
    ├── sql/
    ├── tests/
    ├── database/
    ├── dashboard/
    └── outputs/
```

The actual working environment was Windows, with the repository at:

```text
D:\Github\project-02-operations-excellence-platform
```

VS Code was used as the editor. Git and GitHub Desktop were installed. The local Python environment was created in `.venv`; Pandas and Pytest were installed. The recorded Python version was 3.15.2, Git version 2.56.1.windows.2, and Pytest version 9.2.0.

The Git remote was configured as:

```text
origin https://github.com/Siddh-Walia/project-02-operations-excellence-platform.git
```

The user should not need to repeat the successful environment setup checks when resuming. Check the current state only if a later error indicates that the environment has changed.

# 5. Data profiling: what was discovered

A profiling script was created at:

```text
English/src/data_quality/profile_data.py
```

It successfully generated:

- `English/outputs/dataset_profile.csv`
- `English/outputs/column_profile.csv`

The profile showed that 66 of the 90 columns had no missing values and 24 had at least some missing values. Missingness varies substantially by table and field; it is not automatically a data error.

Some important observations recorded during profiling:

- `programme_contracts.csv` has substantial missingness in `method_detail` (151,967 missing; 77.26%), `winning_ratio_pct` (108,680; 55.25%), `bidders` (62,452; 31.75%), and `houjin_bangou` (39,429).
- `programme_payees.csv` has missing `kind_code` (58,534; 39.37%), `prefecture` (57,054; 38.37%), and `houjin_bangou` (35,331).
- `licenses.csv` has missing `division` (56,018; 42.28%) and `target` (54,954; 41.48%).
- In `company_events.csv`, `old_name`, `old_pref`, and `old_city` are 100% missing in the inspected file; `successor` is 98.46% missing, while city and prefecture are only around 0.26% missing. These fields may be event-specific and should not automatically be labelled invalid.
- Missing corporate identifiers were observed in several tables: awards (2,832), awards with series (1,640), programme contracts (39,429), programme payees (35,331), and 393 missing values in the `last_houjin` field of `award_series`.

The project adopted an important interpretation rule: a high missing percentage can be a property of the source or of the record type. It should be reported and investigated, not automatically “fixed.”

# 6. Data-quality validation

A validator was built at:

```text
English/src/data_quality/validate_data.py
```

The validator uses expected schemas, identifier-column definitions, date-column definitions, and a rule register. It reads CSV files with UTF-8-SIG and CP932 fallback and treats corporate identifiers as strings so leading zeros and identifier formatting are not lost.

The main validation behaviours are:

- Detect expected columns that are missing (critical schema issue).
- Detect missing or blank corporate identifiers (warning).
- Detect exact duplicate rows (warning).
- Detect non-empty date values that cannot be parsed (warning).
- Detect missing source files (critical).
- Produce completeness information by column.

The rule register is stored at:

```text
English/src/data_quality/validation_rules.csv
```

Active implemented rule IDs:

| Rule | Meaning | Severity / state |
|---|---|---|
| DQ001 | Missing corporate identifier | Warning |
| DQ002 | Exact duplicate row | Warning |
| DQ003 | Invalid date value | Warning |
| DQ004 | Missing expected column | Critical |
| DQ007 | Missing source file | Critical |

DQ005 (missing `old_name`) and DQ006 (missing `method_detail`) were retained as pending-investigation concepts rather than active automatic failures. This was deliberate: the meaning of these fields depends on the record type and data-source semantics.

The validator generates these outputs under `English/outputs/`:

- `validation_summary.csv`
- `exception_records.csv`
- `column_completeness.csv`
- `active_validation_rules.csv`

## 6.1 Duplicate-row findings

The default Pandas duplicate check found 1,160 excess duplicate rows in `programme_contracts.csv`. The validator marks all records that belong to duplicate groups using `keep=False`, so the exception report flagged 1,818 rows. These are two different counts because one measures excess repeated occurrences and the other counts every row participating in a duplicated group.

The records were not automatically deleted. A duplicate-looking row may represent repeated source reporting, a legitimate repeated contract/payee relationship, or an actual duplication. The business meaning needs to be checked before deduplication.

In the awards data, 28 repeated `case_no` occurrences across 19 groups were noticed. These may represent multiple suppliers against a case and should not be assumed to be duplicate awards.

## 6.2 Additional interpretation warnings

- Negative or zero `amount_yen` values need source-semantic review before being classified as invalid.
- The unusually large maximum recorded for `winning_ratio_pct` (89,281) needs investigation; do not assume the field has the expected percentage scale until the source parsing and definition are confirmed.
- Payee amounts must not be naively summed as though every payee amount were an independent procurement award. Pass-through or allocation semantics may apply.
- LoreaTec series or forecast outputs are estimates, not necessarily official procurement award totals. Keep estimated and observed values distinct.

# 7. Automated tests

The test suite is in:

```text
English/tests/
```

The data-quality tests in `test_data_quality.py` cover:

1. Detection of null, blank, and whitespace-only values.
2. Calculation of column completeness and missing percentages.
3. Detection of missing identifiers, duplicate rows, and invalid dates.
4. Critical handling of missing expected columns.
5. Consistency between the CSV rule register and the implemented active rules.

Transformation tests were added in:

```text
English/tests/test_transformation.py
```

The recorded successful test command was:

```powershell
python -m pytest English/tests -v
```

The last recorded result for the combined tests was **10 passed** (five data-quality tests and five transformation tests). Rerun the suite after changing relevant code; do not repeatedly rerun checks that have already passed unless there is a reason.

# 8. Ingestion and transformation pipeline

The transformation script is:

```text
English/src/transformation/transform_data.py
```

It reads the seven raw CSVs, writes processed versions to `English/data/processed/`, and creates an ingestion manifest in `English/outputs/`.

Important implementation choices:

- The project directory is resolved relative to the script file, not the current terminal directory.
- The source CSV reader supports UTF-8-SIG and CP932 fallback.
- Corporate identifiers such as `houjin_bangou` and `last_houjin` are preserved as strings.
- Whitespace is trimmed and blank strings are converted to missing values.
- Identifier columns are not converted to numbers.
- Records are not removed, values are not imputed, and date formats are not changed merely for convenience.
- Processed files are written via a temporary file and then replaced, reducing the chance of leaving a partially written output.
- The script records source SHA-256, encoding, source row count, processed row count, column counts, status, and details in a manifest.
- It checks that row count and column order remain unchanged.

The recorded successful run processed all seven datasets:

| Dataset | Source rows | Processed rows | Result |
|---|---:|---:|---|
| awards | 310,957 | 310,957 | Successful |
| award_series | 42,370 | 42,370 | Successful |
| awards_with_series | 183,784 | 183,784 | Successful |
| company_events | 88,485 | 88,485 | Successful |
| licenses | 132,488 | 132,488 | Successful |
| programme_contracts | 196,696 | 196,696 | Successful |
| programme_payees | 148,679 | 148,679 | Successful |
| **Total** | **1,103,459** | **1,103,459** | **7 successful, 0 failed** |

The generated manifest is:

```text
English/outputs/ingestion_manifest.csv
```

This pipeline was committed and pushed to GitHub in commit `5dc83e9` on branch `main`, with commit message:

```text
Implement reproducible data ingestion and transformation
```

The recorded Git commands were:

```powershell
git add English/src/transformation/transform_data.py
git add English/tests/test_transformation.py
git commit -m "Implement reproducible data ingestion and transformation"
git push origin main
```

This establishes that the transformation code and its tests were published in that commit. It does **not** establish that every generated dataset or report was published.

# 9. SQLite and source consistency checks

The project includes a SQLite database and database workstream. A prior inspection of the user-provided files recorded the following:

- The database had eight tables.
- Its `awards` table had 310,957 records.
- The inspected processed `awards.csv` had 310,957 rows and nine columns.
- The processed CSV was reported to match the database `awards` table row-for-row.
- The raw `awards.csv` had the same row and column counts but differed from the processed version in 433 cells. Approximately 30 supplier-name values had whitespace differences.
- The processed awards file had 22,824 distinct supplier-name values; the raw version had 22,826.

These observations explain why the cleaned processed file was chosen for supplier lookup generation and for the dashboard. Preserve the raw source and do not overwrite it.

The database and file comparison should be rerun if the database is rebuilt or the transformation logic changes. The details above are historical inspection findings, not a claim that the database was recently regenerated.

# 10. Power BI dashboard work

Power BI Desktop was installed (recorded version 2.160.1233.0, November 2026). An initial ODBC issue was resolved by installing an SQLite ODBC driver associated with Christian Werner Software and Consulting. Data was then imported and a model was created.

The dashboard is being built for a business audience, with the intent that charts answer real questions and can be tied to defensible observations. Avoid making a chart simply because it looks attractive.

## 10.1 Procurement overview page

A page named `PROCUREMENT OVERVIEW` was created. Four KPI cards were added using these measures:

- `Award Records`
- `Unique Procurement Cases`
- `Identified Suppliers`
- `Median Award Price JPY`

Display measures were also created:

```DAX
Award Records Card = FORMAT([Award Records], "#,##0")
Unique Procurement Cases Card = FORMAT([Unique Procurement Cases], "#,##0")
Identified Suppliers Card = FORMAT([Identified Suppliers], "#,##0")
Median Award Price Card = "¥" & FORMAT([Median Award Price JPY], "#,##0")
```

## 10.2 Data-quality measures

The following measures were created using the `column_completeness` table:

```DAX
Profiled Columns =
COUNTROWS(column_completeness)

Columns With Missing Values =
CALCULATE(
    COUNTROWS(column_completeness),
    column_completeness[missing_count] > 0
)

Missing Cells =
SUM(column_completeness[missing_count])

Weighted Cell Completeness % =
DIVIDE(
    SUM(column_completeness[total_records])
        - SUM(column_completeness[missing_count]),
    SUM(column_completeness[total_records]),
    0
)
```

The last measure is weighted by the total cell population represented by the rows included in the measure. It should be clearly labelled and its filter context understood; it is not a simple average of per-column completeness percentages.

## 10.3 Charts created

1. **Award Records by Fiscal Year.** The user found fiscal-year values from around 2012 through 2026. Thousands separators were disabled on the fiscal-year axis because the year is a category/label, not a magnitude. The 2026 period may be partial and must be labelled or filtered appropriately before interpreting it as a full year.
2. **Top 5 Procurement Methods by Award Records.** The English label field `Award_Method_Lookup[method_label_en]` was used with `Award Records` and a Top N filter set to five. The title was set to `TOP 5 PROCUREMENT METHODS BY AWARD RECORDS`.
3. **Top Suppliers by Award Records.** The initial chart used the Japanese supplier name in `awards[supplier_name]`, so labels appeared in Japanese. This motivated a separate English supplier reference table. Do not overwrite the source Japanese name field.

Power BI relationship details and all report-page settings have not been fully audited in this log. Continue from the user's actual current PBIX/model rather than recreating the report or assuming every relationship is correct.

# 11. Supplier-name lookup work (latest active workstream)

The supplier lookup was designed as a separate reference/dictionary table. Its purpose is to map a stable corporate number to the observed Japanese supplier name and a carefully sourced English display name.

The intended columns are:

- `houjin_bangou`
- `supplier_name_ja`
- `supplier_name_en`
- `translation_status`
- `source`

The source file for building it is the **processed** awards file:

```text
English/data/processed/awards.csv
```

The script was originally named `build_supplier_lookup.py`, then the user requested that it be renamed to:

```text
English/src/transformation/supplier_lookup.py
```

The correct command to run it is:

```powershell
python English/src/transformation/supplier_lookup.py
```

The script reads identifiers as strings, trims whitespace, treats empty strings as missing, identifies corporate numbers associated with more than one distinct Japanese supplier name, and prepares lookup and exception outputs. It does not automatically translate names or select one name where there is a conflict.

Its outputs are:

```text
English/data/reference/supplier_name_lookup.csv
English/outputs/supplier_name_conflicts.csv
English/outputs/suppliers_without_corporate_number.csv
```

## 11.1 Findings from the generated lookup files

The user ran the script and uploaded all three generated CSV files for inspection. The recorded results were:

| Check | Result |
|---|---:|
| Supplier lookup rows | 22,699 |
| Unique corporate numbers | 22,699 |
| Duplicate corporate numbers in lookup | 0 |
| Corporate numbers with 13 digits | 22,699 |
| Conflicting corporate numbers | 7 |
| Records involved in name conflicts | 38 |
| Distinct supplier names with no corporate number | 565 |
| Records without corporate number | 2,832 |
| English names populated when generated | 0 |

This is a useful structural result: there is one lookup row per corporate number, so the lookup can potentially form the “one” side of a one-to-many relationship to awards. It is still necessary to check data types and keys in Power BI.

Seven corporate numbers were associated with multiple Japanese supplier names. Examples in the prior report included:

- `1010001086672`: テプコカスタマーサービス株式会社 / テプコ・ソリューション・アドバンス株式会社
- `1011101010480`: 株式会社オフィス２４ / 株式会社バルテック
- `4010001059584`: アートセッティングデリバリー株式会社 / ヤマトホームコンビニエンス株式会社

Do not choose a single name automatically. Keep the conflict report and determine whether the cases reflect name changes, corporate restructuring, source inconsistencies, or other semantics. The conflict report is the audit trail.

The 2,832 records without a corporate number represent 565 distinct Japanese supplier-name values. Examples noted in the earlier inspection included プランニングゆう (97 records), トータルリカバリィサービス (88), マッキンゼー・アンド・カンパニー・インコーポレイテッド・ジャパン (56), コニカミノルタビジネスソリューションズ株式会社 (53), and エコクリーン (52). Do not match these records by name automatically. Similar names can identify different entities; names can also change over time.

## 11.2 Priority supplier names identified for the dashboard

The following five suppliers were identified as the highest-volume examples in the prior inspection of awards:

| Rank | Japanese name | Award records | Corporate number |
|---:|---|---:|---|
| 1 | 株式会社三菱総合研究所 | 1,863 | `6010001030403` |
| 2 | 日本電気株式会社 | 1,772 | `7010401022916` |
| 3 | 株式会社ケーネス | 1,382 | `8010401009458` |
| 4 | 富士通株式会社 | 1,078 | `1020001071491` |
| 5 | 株式会社セノン | 1,073 | `3011101023258` |

These values are carried forward from the previous file inspection. Recompute them from the latest processed `awards.csv` if the dataset or transformation output changes.

## 11.3 English-name mapping decisions and caveats

The working guidance supplied in the prior conversation was:

| Corporate number | Proposed English display name | Proposed status |
|---|---|---|
| `6010001030403` | Mitsubishi Research Institute, Inc. | `VERIFIED_OFFICIAL` (proposed; source should be rechecked when finalising) |
| `7010401022916` | NEC Corporation | `VERIFIED_OFFICIAL` (proposed; source should be rechecked when finalising) |
| `8010401009458` | Kenes | `ROMANISED_UNOFFICIAL` (proposed; not an official English name) |
| `1020001071491` | Fujitsu Limited | `VERIFIED_OFFICIAL` (proposed; source should be rechecked when finalising) |
| `3011101023258` | SENON LIMITED | `VERIFIED_OFFICIAL` (proposed; source should be rechecked when finalising) |

The supplier `株式会社ケーネス` was deliberately not assigned an official English name because the previous investigation did not establish an authoritative company-published English rendering. A third-party record reportedly used “Kenes,” but that is not equivalent to an official company name. Another similarly named Japanese entity, 株式会社ケネス, must not be confused with 株式会社ケーネス. The proposed `Kenes` entry is only a romanisation/display aid and should retain an explicitly non-official status unless an authoritative source confirms otherwise.

The proposed source URLs from the prior guidance were:

- Mitsubishi Research Institute: `https://www.mri.co.jp/company/info/profile/index.html`
- NEC: `https://group.nec/global/en/about/corporate/profile/`
- Fujitsu: `https://global.fujitsu/-/media/Project/Fujitsu/Fujitsu-HQ/sustainability/reports/2024/fujitsudatabook2024-08-en.pdf`
- SENON: `https://www.senon.co.jp/company/outline/`
- gBizINFO corporate reference for the Kenes record: `https://info.gbiz.go.jp/hojin/ichiran?hojinBango=8010401009458`

**Important current-state distinction:** The conversation gave instructions for the user to edit `supplier_name_lookup.csv` directly in Excel and save it as CSV UTF-8. There is no confirmation in the recorded history that the user completed those edits or re-uploaded the edited file. Therefore, the generated file should still be treated as having zero English names until the updated file is inspected. The proposed five rows are not to be treated as completed edits.

# 12. Exact latest state and next actions

At the time this log was prepared, the work had reached the supplier-lookup mapping stage.

## 12.1 Immediate next action

1. Open `English/data/reference/supplier_name_lookup.csv` in Excel or another spreadsheet application.
2. Find each target row by the `houjin_bangou` corporate number, not by a potentially ambiguous supplier name.
3. Enter the proposed English display names, translation statuses, and source URLs only after checking the company sources.
4. Keep the Japanese name and corporate number unchanged.
5. For `8010401009458`, keep the status explicitly non-official if using `Kenes`; do not label it `VERIFIED_OFFICIAL`.
6. Leave all other English names blank or pending until verified.
7. Save using **CSV UTF-8 (Comma delimited)**. Preserve all rows and columns.
8. Upload the updated CSV in the conversation so it can be checked for encoding, changed rows, duplicate keys, and correct status/source fields.

The user prefers editing this reference CSV in Excel rather than manually editing data rows in VS Code. Use that workflow.

## 12.2 Then connect the lookup to Power BI

After the edited CSV has been checked:

1. Import `supplier_name_lookup.csv` into Power BI.
2. Ensure `supplier_name_lookup[houjin_bangou]` and `awards[houjin_bangou]` are both Text data type. Do not let the importer convert corporate numbers to numeric values.
3. Create a one-to-many relationship from the unique lookup corporate number (one side) to the awards corporate number (many side), with single-direction filtering from lookup to awards.
4. Confirm there are no duplicate keys on the lookup side and inspect unmatched/missing identifiers.
5. Use `supplier_name_lookup[supplier_name_en]` for the supplier chart axis. Keep `supplier_name_ja` available in tooltip/detail for traceability.
6. Do not silently drop pending or non-official translations. Decide and label which statuses are included in the visual, or clearly disclose the status.
7. Reconcile the chart counts against the source awards table and the previously reported top-five values.

The exact Power BI menu clicks should be given to the user in beginner-friendly order when this stage begins. Do not assume the relationship already exists.

## 12.3 Remaining project work after supplier chart

- Finish the Procurement Overview page and review its measures and date context.
- Build the Data Quality dashboard/page using completeness and validation outputs.
- Decide which additional procurement questions can be answered reliably with available fields.
- Write findings grounded in actual query results and disclose caveats, including partial 2026 coverage and possible limitations in supplier identification.
- Complete the SQL analysis and ensure it is consistent with the dashboard definitions.
- Complete database/schema and reproducibility instructions.
- Review dataset/source licences and determine which data artefacts can be published.
- Prepare the English project case study and README; then localise user-facing documentation and report labels into Japanese.
- Decide and implement a public way for recruiters to view the Power BI dashboard without login. Do not assume that a public Power BI embed is free or available; confirm current publishing and licensing options before choosing.
- Integrate the project into the portfolio website with a clear problem, data, method, quality controls, findings, limitations, dashboard presentation, and GitHub links.
- Push all permitted deliverables to GitHub and verify the public repository from a clean browser session.
- Verify the portfolio website publicly and confirm no essential artefact is left only on the laptop.

# 13. Publication and status labels

Use these labels consistently in future project instructions:

- **LOCAL** — exists on the temporary laptop only, or has been edited locally but not published.
- **GITHUB** — committed and successfully pushed to the public repository.
- **WEBSITE** — publicly integrated into the portfolio website and verified in a browser.

Never say “both” as a status because it hides where the deliverable actually exists. State each destination explicitly. Saving in VS Code or Excel does not mean a deliverable is on GitHub. Staging with `git add` does not publish it; commit and push are required. A GitHub commit does not automatically mean the portfolio page has been updated.

# 14. Working instructions for the next assistant or future session

The user is directing a build, not asking for a programming course. Give practical steps and keep the work moving.

- When the user says **“Next”**, provide the next implementation step immediately. Do not make them type “OK” between every small step.
- Give the complete action list for that stage: what the user does, what the assistant will inspect or prepare, the file paths, commands, expected outputs, and what follows.
- For Power BI, the user is a beginner. Give exact click-by-click instructions, one coherent task at a time, without assuming interface knowledge.
- When code must be corrected, provide a complete replacement file, not a list of isolated line edits.
- Do not repeat successful environment checks or ask the user to verify things that have already been confirmed.
- Do not ask the user to manually calculate or report values when the relevant uploaded file or project output can be inspected directly.
- Keep the dashboard connected to real business questions and defensible findings. Explain what a visual means and what it does not mean.
- Preserve the agreed scope: Power BI primary dashboard; no Streamlit; no cloud infrastructure, authentication, APIs/live integrations, real-time processing, ML, or full workflow application.
- Do not publish raw data or derived files until licensing and source conditions have been reviewed.
- Distinguish proposed work from completed work and local work from published work.

## Suggested first message when resuming

> We are continuing the Business Process Automation & Data Quality portfolio project. Read `PROJECT_WORK_LOG.md` first. The last confirmed stage was generation and structural inspection of the supplier lookup files. The user was instructed to update `English/data/reference/supplier_name_lookup.csv` in Excel, but completion of those edits has not been confirmed. Start by checking the updated CSV if it is available; otherwise continue with the exact Excel editing step. Do not restart completed profiling, validation, transformation, or environment setup. Follow the existing scope and publication rules in the work log.

# 15. Master completion tracker

| Workstream | Last known status | Evidence / remaining condition |
|---|---|---|
| Project concept and scope | Defined | Project name, target roles, principles, and exclusions recorded in this log; charter exists in project materials |
| Dataset selection and acquisition | Completed locally | Seven CSVs downloaded; licence/redistribution review still required |
| Data profiling | Implemented and run | Profiling reports generated |
| Data-quality rules | Implemented | Active rule register and validator exist |
| Data-quality tests | Passed | Five tests recorded as passed |
| Ingestion/transformation | Implemented and run | Seven files processed, row counts preserved |
| Transformation tests | Passed | Five tests recorded as passed; combined suite 10 passed |
| Transformation code publication | Published to GitHub | Commit `5dc83e9` on `main` |
| SQLite/database inspection | Previously inspected | Eight tables; awards table matched processed CSV at time of inspection |
| Procurement Overview KPIs | Built in Power BI | Four cards and measures recorded |
| Fiscal-year chart | Built in Power BI | 2026 may be partial; disclose/handle it |
| Procurement-method chart | Built in Power BI | Top five method visual with English lookup labels |
| Supplier English lookup script | Implemented and run locally | Script renamed `supplier_lookup.py`; output counts recorded |
| Supplier lookup structure | Checked | 22,699 unique corporate-number rows, no duplicate lookup keys |
| Supplier name conflicts | Identified | Seven corporate numbers / 38 records require review |
| Suppliers without corporate number | Identified | 2,832 records / 565 distinct names; no automatic matching |
| English supplier-name mapping | In progress | Four proposed official names and one proposed non-official romanisation; user edits not confirmed |
| Power BI supplier lookup relationship | Pending | Import reference table, confirm Text types, create one-to-many relationship |
| Data Quality dashboard | Pending | Build using profiling and validation outputs |
| Business findings and recommendations | Pending | Must be calculated, evidence-based, and caveated |
| SQL analysis and documentation | Pending / not fully verified | Inspect existing files before adding or replacing work |
| Data licence review | Pending | Required before publishing data files |
| English final case study | Pending | Complete after analysis and dashboard findings |
| Japanese localisation | Pending | Mirror English functionality and structure |
| Public dashboard access method | Pending | Confirm current licensing and public-view options |
| GitHub final publication | In progress | Code commit exists; audit remaining permitted deliverables and push them |
| Portfolio website integration | Pending | Public case study and links need to be added and verified |
| Clean-room reproducibility check | Pending | Recruiter-style run-through from public GitHub materials |

---

**End of work log.** Update this file whenever a meaningful project milestone is completed, a key decision changes, a new data issue is discovered, or a deliverable is committed and pushed. Add the date, the evidence, and whether the artefact is LOCAL, GITHUB, or WEBSITE.
