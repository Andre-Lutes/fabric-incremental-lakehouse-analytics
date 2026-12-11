# Microsoft Fabric — Incremental Sales Lakehouse Pipeline

**English** | [Português (Brasil)](README.pt-BR.md)

**End-to-end data engineering and business intelligence portfolio project**  
Microsoft Fabric · OneLake · PySpark · Delta Lake · Data Factory · SQL · Direct Lake · DAX · Power BI · REST API

Developed and executed in Microsoft Fabric in December 2026 as an independent, hands-on learning project, with AI-assisted implementation and validation. The objective is to demonstrate an incremental sales data workflow from raw files to a business-facing analytical report, including quality controls, orchestration and reproducible checks.

## Architecture

![Incremental Lakehouse architecture](images/architecture.png)

- **Bronze:** discover immutable daily CSVs dynamically, append only new files, and compare previously loaded data with its source (including duplicate multiplicity). Reject missing or modified historical files before writing.
- **Silver:** safely cast data types, apply business quality rules, quarantine invalid rows, and retain the latest valid version per order using deterministic tie-breakers. Calculate gross sales, rounded discounts and net sales.
- **Gold:** rebuild daily revenue, revenue by payment status, data quality summary and file ingestion control from the validated data.
- **Orchestration:** Data Factory runs the PySpark notebook and Fabric Monitor records execution status. A daily schedule was tested successfully.
- **Analytics:** a Direct Lake semantic model combines Silver sales detail and two Gold control tables, with 19 DAX measures. A notebook uses the Fabric REST API and PBIR JSON to deploy a separate three-page Power BI report.

Only Bronze is incrementally appended; Silver and Gold are rebuilt on each successful run. The design assumes immutable input files and a single writer. It is not a CDC or real-time streaming implementation.

## Validated results

| Metric | Result |
|---|---:|
| Source CSV files | 5 |
| Raw records | 317 |
| Valid records before deduplication | 310 |
| Rejected records | 7 |
| Records removed by deduplication | 53 |
| Final unique orders | 257 |
| Data validity rate | 97.79% |
| Rejection rate | 2.21% |
| Paid / Pending / Cancelled | 116 / 72 / 69 |
| Payment rate | 45.14% |
| Gross sales (all statuses) | 1,184,835.24 |
| Total discount (all statuses) | 91,515.84 |
| Net sales (all statuses) | 1,093,319.40 |
| Paid revenue (net sales of paid orders) | 508,684.11 |
| Average paid-order ticket | 4,385.21 |

Amounts are shown in dataset units; the source CSVs contain no explicit currency field. Data validity measures rule compliance before deduplication, not overall accuracy against a real-world source.

The counts and financial totals were independently reproduced using the included standard-library Python test. The Fabric notebook also reconciles stored Bronze, Silver and Gold data and grouped results. The screenshots below show the original working report; they are cropped to avoid exposing account and environment details.

## Power BI report

### Sales Overview

Commercial and financial performance, daily net sales across all payment statuses, and order status distribution.

![Sales Overview](images/sales-overview.png)

### Data Quality

Raw, valid, rejected, deduplicated and final record counts, with validity and rejection rates.

![Data Quality](images/data-quality.png)

### Pipeline Monitoring

File-level ingestion counts and timestamps. The actual execution history is available separately in Fabric Monitor.

![Pipeline Monitoring](images/pipeline-monitoring.png)

### Execution evidence

![Fabric Monitor successful pipeline runs](images/pipeline-run-history.png)

The original environment recorded a successful scheduled execution on December 10, 2026 at 08:00 Brasília time. This is a demonstration, not a production uptime or SLA claim.

## Repository layout

```text
data/raw/                  Five original demonstration CSV files
notebooks/                 PySpark pipeline, report deployment and definition export
pipelines/                 Data Factory pipeline JSON template
powerbi/                   PBIR report, TMDL semantic model and theme
sql/                       Read-only validation queries
tests/                     Independent sample validation (Python standard library)
docs/                      Architecture source, reproduction guide and validation notes
images/                    Architecture and cropped execution/report evidence
```

## Reproduce

For the local data check (Python 3.10+; no cloud credentials or third-party dependencies required):

```bash
python tests/validate_sample.py
```

For the full Fabric workflow, follow [the reproduction guide](docs/reproduction.md). You need your own Fabric-enabled workspace and capacity, a schema-enabled Lakehouse, and permissions to create items and use the REST API. The notebooks and exported definitions contain intentional `YOUR_...` placeholders; they are templates, not a one-click deployment package. The original private backup should remain outside the public repository.

## Engineering decisions and limitations

- The Day 04 malformed identifier `000001` (zero) is explicitly quarantined; the valid identifier `O00001` (letter O) is preserved and updated by Day 05. This is a documented source-specific correction, not a generic ID validation strategy.
- Deduplication selects the latest valid record using `updated_at`, file-day ordering, filename, a record hash and ingestion time. An update does not necessarily increase the count of unique orders.
- Financial values are calculated using Spark decimal types with per-order discount rounding. The exported model uses double for several amount columns; future production work could evaluate fixed-decimal model types.
- The report has no date dimension or star schema in this version. Control tables are separate from the detailed fact table; their measures represent overall ingestion/quality totals, not sales filter context.
- No production security, load, concurrency, CI/CD or disaster-recovery guarantees are claimed. The sanitized artifacts have not been redeployed in a second Fabric environment.

See [validation and publication notes](docs/validation.md).

## Native Git integration

The original Fabric workspace was also connected to a private GitHub repository (`main`, `fabric/`). The initial synchronization on December 10, 2026 committed nine items: one Lakehouse definition, four notebooks, one Data Factory pipeline, two reports and one semantic model. The GitHub directory listing confirmed the commit. Lakehouse data and the SQL analytics endpoint are not separate versioned items in that commit. This public-facing package is independent of the private synchronization repository; the native Git history is not included.
