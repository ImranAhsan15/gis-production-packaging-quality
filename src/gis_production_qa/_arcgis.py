def require_arcpy():
    try:
        import arcpy
    except ImportError as exc:
        raise RuntimeError(
            "ArcPy is required. Run this operation from the ArcGIS Pro Python environment."
        ) from exc
    return arcpy
