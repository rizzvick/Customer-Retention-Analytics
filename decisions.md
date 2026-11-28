# Decisions Log

Deviations from FINAL_PROJECT_SPECIFICATION.md, with justification.

## 2026-07-29 — Power BI file generation

Spec requires a delivered `telco_dashboard.pbix` (Section 9). The implementation
environment is a Linux sandbox without Power BI Desktop (a Windows/Microsoft
application) and without programmatic access to the Power BI file format.

**Resolution:** `export_for_powerbi.py` will produce all required flat CSVs into
`outputs/powerbi_exports/` exactly as specified, plus a detailed page-by-page
build specification (visuals, fields, titles, risk-tier color coding) so the
five-page `.pbix` can be assembled directly in Power BI Desktop by the user.
An equivalent HTML/JS dashboard can optionally be built as a viewable stand-in.
