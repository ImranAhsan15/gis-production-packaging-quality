# ArcMap to ArcGIS Pro migration

The historical Organizer used an ArcMap Python add-in and personal geodatabase (`.mdb`). The modern implementation uses:

- ArcGIS Pro / Python 3
- file geodatabase (`.gdb`)
- `CreateFileGDB`
- `CreateFeatureDataset`
- `ExportFeatures`
- explicit parameter-driven assignment/support-layer inputs

The legacy source is preserved unchanged/reviewed for provenance and is not the recommended runtime.
