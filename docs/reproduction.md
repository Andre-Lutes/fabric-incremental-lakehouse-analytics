# Reproduction guide

**English** | [Português (Brasil)](reproduction.pt-BR.md)

## 1. Prepare Fabric

Create a dedicated workspace backed by a Fabric-enabled capacity and a schema-enabled Lakehouse named `lh_incremental_sales`. In the Lakehouse, create schemas `bronze`, `silver`, and `gold` and upload the five CSVs to `Files/raw` without changing their names or contents. Do not reuse a production Lakehouse: Silver and Gold tables are overwritten by the notebook.

Import `notebooks/nb_incremental_sales_pipeline_v2.ipynb`, attach the Lakehouse as the default Lakehouse, and set `expected_lakehouse_id` and `expected_workspace_id` in its first code cell to your actual item and workspace UUIDs. Retain the target verification. Run all cells using the Fabric PySpark runtime. Review the final assertions and output.

For a staged test, start with Days 01–03, run the notebook, then add Day 04 and rerun, then add Day 05 and rerun. Leave earlier files untouched. Rerun with no new files to confirm that Bronze does not grow. The final sample totals are in the README. The sample test can also be executed locally; it does not simulate Spark or Delta writes.

## 2. Orchestrate

Create a Data Factory pipeline and add a Notebook activity linked to the imported PySpark notebook. Use `pipelines/pl_incremental_sales/pipeline-content.json` as the reference for its configuration; replace `YOUR_PIPELINE_NOTEBOOK_ID` and `YOUR_WORKSPACE_ID` if using the definition API. The activity timeout was 30 minutes with zero retries. Validate and run the pipeline manually before enabling a schedule. `pipeline_schedule.example.json` records the original daily 08:00 Brasília schedule (December 9–11, 2026), disabled intentionally; change dates and enable only if desired. Inspect Fabric Monitor for results. Stop idle interactive notebook sessions when finished.

## 3. Semantic model

Create a Direct Lake semantic model named `sm_incremental_sales` with `silver.incremental_sales`, `gold.data_quality_summary` and `gold.ingestion_control`. The three TMDL table files include all 19 measures and their formats. The exported definition's `expressions.tmdl` contains the OneLake data source; replace `YOUR_WORKSPACE_ID` and `YOUR_LAKEHOUSE_ID` with your target IDs before using the definition. Alternatively, use the model editor to recreate measures from the TMDL files. No relationships between the three tables are required for the implemented pages.

## 4. Report

Two routes are available; choose one:

- **Reference definition:** `powerbi/rpt_incremental_sales_final/` contains the exported PBIR definition and resources. Set `YOUR_WORKSPACE_NAME` and `YOUR_SEMANTIC_MODEL_ID` in `definition.pbir` to the new workspace and semantic model. Use the supported Fabric report-definition API to package and deploy the parts. This folder is not a PBIX or a complete Power BI Desktop PBIP project.
- **Deployment notebook:** create an initial report `rpt_incremental_sales` based on the semantic model, import `powerbi/fabric_analytics_theme.json`, and save it. Import `notebooks/nb_deploy_incremental_sales_report.ipynb`, set `WORKSPACE`, `SOURCE_REPORT` and `MODEL` to your own UUIDs and run all cells. It reads the original report theme and builds a separate `rpt_incremental_sales_final`. It does not overwrite an existing final report. Verify all three pages and their values.

The notebook uses the authenticated Fabric user's token in memory; do not paste credentials into the notebook. Item creation and definition retrieval require suitable permissions. Official references are linked in the deployment notebook.

## 5. Optional backup

`notebooks/nb_export_fabric_definitions.ipynb` exports the pipeline, final report and semantic model to a ZIP under `Files/exports`. Set `WORKSPACE_ID` and `LAKEHOUSE_ID` to your own IDs. Keep generated exports private until inspected. Do not upload tokens, private connection details, runtime logs or raw backups to GitHub.

## 6. Validate

Run the read-only queries in `sql/validation.sql` through the Lakehouse SQL analytics endpoint after tables have synchronized. Compare the Power BI values against the expected results. Verify a scheduled pipeline run in Fabric Monitor if you enable scheduling. This repository is a portable reference with manual binding steps, not a validated automated cross-workspace deployment.
