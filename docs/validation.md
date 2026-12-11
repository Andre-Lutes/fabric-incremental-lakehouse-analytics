# Validation and publication notes

**English** | [Português (Brasil)](validation.pt-BR.md)

## Evidence and independent checks

The original Fabric workspace successfully executed the pipeline, generated the semantic model and deployed the report. The three pages were visually inspected in the original environment. The backup export reported 3 pipeline parts, 35 report parts and 8 semantic model parts (46 total). Its ZIP integrity check passed locally. The original backup included a `.schedules` file despite the generated backup README stating otherwise; the schedule is retained as a disabled example, not an active definition.

For the public copy, the standard-library test reproduces the known sample counts, latest valid order update and exact decimal financial totals. It validates the fixed five-file sample, not Spark runtime behavior; when a nonidentical tie remains after the primary ordering, it explicitly defers to the Spark hash rule. Notebook Python syntax and notebook structure were checked, as were exported JSON parsing, page and visual counts and measure references. The sanitized versions have not been executed in Fabric.

## Public-copy adjustments

- Selected the exported V2 notebook and the exported deployment notebook, not older duplicate downloads. Removed notebook cell outputs, runtime metadata and execution counts; set environment identifiers to explicit placeholders. Original files were not edited.
- Preserved the business rules and report layout. Replaced workspace, Lakehouse, notebook, source report and semantic model IDs and the workspace name in the report connection string; keep model lineage tags and PBIR visual/page identifiers, which are internal structural references rather than account credentials.
- Omitted the three `.platform` files with zero logical IDs. This is not a directly syncable Fabric Git Integration export. Generate platform metadata in your target environment if needed.
- Moved the exported schedule into `docs/pipeline_schedule.example.json` and disabled it. Run history is shown via cropped screenshot, not a raw run log.
- Renamed Days 04 and 05 to their original names (without Windows duplicate-download suffix). Preserved CSV bytes. Review the right to publish any source data before making a repository public; the demo contains order/customer/product identifiers and simulated-looking transactions, but no independent provenance attestation was supplied.
- Cropped the supplied report and pipeline monitor screenshots to exclude browser URLs, account and workspace information. The table in Pipeline Monitoring shows a scrollbar, as in the original report.
- Retained the exported report theme resources to preserve the definition; they include the platform's default theme. No repository license was selected on the author's behalf.

The original data and cloud resources were not modified. This is a static portfolio package; production credentials, capacity, tenant setup and Fabric authorization are not included. Before publishing, inspect the files and screenshots yourself and ensure you have permission to distribute the data and exported resources.
