# GIS Production Data Packaging & QA Toolkit


> **Documentation convention.** This reference follows the organization commonly used in ArcGIS Pro geoprocessing help (for example, Summary, Usage, Parameters, Python syntax, Code sample, Environments, and licensing/requirements). It documents independent portfolio software and is not Esri documentation.

## CreateAssignmentPackage

### Summary

Creates an assignment-specific file geodatabase, creates base/support feature datasets using the assignment boundary spatial reference, selects one assignment boundary, optionally writes editor metadata, extracts relevant support layers, optionally title-cases a text field, and creates a UID summary table.

### Syntax

```python
gpq.CreateAssignmentPackage(
    assignment_boundary,
    assignment_field,
    assignment_value,
    output_folder,
    editor_id=None,
    editor_field="EDITOR",
    support_layers=None,
    boundary_output_name="EA_Boundary",
    base_dataset_name="basedata",
    support_dataset_name="support_gis_layer",
    package_name=None,
    summary_uid_field=None,
)
```

### Support-layer specification

Each support layer is a dictionary:

```python
{
    "input": roads,
    "output_name": "road_network",
    "where_clause": "addi_rd = 1 OR addi_rd = 2",
    "spatial_relationship": "INTERSECT",
    "write_editor": True,
    "title_case_field": None,
}
```

### Usage

The tool modernizes the historical Editor-Specific Geodatabase Organizer. The original workflow created a personal geodatabase; the modern implementation creates a file geodatabase suitable for ArcGIS Pro.

---

## ValidateUIDWorkbooks

### Summary

Cross-validates identifiers between two Excel worksheets. It can filter each workbook to a target administrative/production subset, report duplicate UIDs, report records missing from either source, and compare additional fields for records with matching UIDs.

### Syntax

```python
gpq.ValidateUIDWorkbooks(
    workbook_a,
    workbook_b,
    sheet_a,
    sheet_b,
    uid_field,
    filters_a=None,
    filters_b=None,
    compare_fields=None,
)
```

### Returned report

- `rows_a`
- `rows_b`
- `duplicate_uid_a`
- `duplicate_uid_b`
- `missing_in_b`
- `missing_in_a`
- `field_mismatches`

---

## CheckAssignmentPackage

### Summary

Checks whether a generated geodatabase contains required feature datasets and datasets before delivery.

### Syntax

```python
gpq.CheckAssignmentPackage(
    geodatabase,
    required_feature_datasets=("basedata", "support_gis_layer"),
    required_datasets=None,
)
```

## Environments

- ArcGIS Pro / ArcPy for geodatabase packaging and package QA
- Python 3 + pandas + openpyxl for workbook UID validation
