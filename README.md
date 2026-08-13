# GIS Production Data Packaging & QA Toolkit

**ArcGIS Pro / Python automation for assignment-specific geodatabase packaging, identifier cross-validation, metadata preparation, and delivery completeness checks.**

This repository focuses on GIS production engineering: creating controlled subsets of operational data, preserving required spatial context, validating identifiers across tabular sources, and checking that a delivery package is complete before handoff.

## Public API

```python
import gis_production_qa as gpq

gpq.CreateAssignmentPackage(...)
gpq.ValidateUIDWorkbooks(...)
gpq.CheckAssignmentPackage(...)
```

## Core workflows

| Function | Purpose |
|---|---|
| `CreateAssignmentPackage` | Build an assignment-specific file geodatabase and supporting metadata/layers |
| `ValidateUIDWorkbooks` | Cross-check identifiers, duplicates, missing records, and code mismatches between workbooks |
| `CheckAssignmentPackage` | Verify expected package contents before delivery |

## Production pattern

```text
Authoritative source data + assignment boundary
                ↓
controlled extraction / packaging
                ↓
identifier and schema QA
                ↓
package completeness checks
                ↓
reproducible delivery unit
```

## Installation

For ArcGIS operations, use an ArcGIS Pro Python environment:

```bash
python -m pip install -e .
```

The workbook validation component uses `pandas` and `openpyxl`, which are declared in `pyproject.toml`.

## Validation and testing

Pure UID validation is unit-tested independently of ArcPy. Geodatabase packaging and ArcGIS dataset checks require ArcGIS Pro integration testing with representative inputs.

```bash
pytest -q
```

## Repository structure

```text
src/gis_production_qa/           maintained package
examples/                        usage examples
tests/                           UID validation tests
docs/TOOL_REFERENCE.md           ArcGIS-style reference
docs/ARCMAP_TO_PRO_MIGRATION.md  modernization notes
docs/LEGACY_PROVENANCE.md        historical provenance
legacy/                          two representative historical sources
CITATION.cff                     software citation metadata
```

## Documentation

- [ArcGIS-style tool reference](docs/TOOL_REFERENCE.md)
- [ArcMap-to-Pro migration](docs/ARCMAP_TO_PRO_MIGRATION.md)
- [Legacy provenance](docs/LEGACY_PROVENANCE.md)

## Citation

Citation metadata are provided in [`CITATION.cff`](CITATION.cff).
