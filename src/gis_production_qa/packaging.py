from pathlib import Path
from ._arcgis import require_arcpy
from .validation import require, validate_layer_specs, ParameterValidationError

def _require_fields(arcpy, dataset, fields, tool):
    existing = {f.name for f in arcpy.ListFields(dataset)}
    missing = [f for f in fields if f and f not in existing]
    if missing:
        raise ParameterValidationError(
            f"{tool}: missing field(s) in {dataset}: {', '.join(missing)}."
        )

def _sql_literal(value):
    if isinstance(value, (int, float)):
        return str(value)
    return "'" + str(value).replace("'", "''") + "'"

def CreateAssignmentPackage(
    assignment_boundary,
    assignment_field,
    assignment_value,
    output_folder,
    *,
    editor_id=None,
    editor_field="EDITOR",
    support_layers=None,
    boundary_output_name="EA_Boundary",
    base_dataset_name="basedata",
    support_dataset_name="support_gis_layer",
    package_name=None,
    summary_uid_field=None,
):
    """
    Create an editor/assignment-specific file geodatabase and package only the
    boundary and support features relevant to that assignment.
    """
    tool = "CreateAssignmentPackage"
    for name, value in {
        "assignment_boundary": assignment_boundary,
        "assignment_field": assignment_field,
        "assignment_value": assignment_value,
        "output_folder": output_folder,
    }.items():
        require(value, name, tool)
    support_layers = validate_layer_specs(support_layers, tool)

    arcpy = require_arcpy()
    _require_fields(arcpy, assignment_boundary, [assignment_field], tool)

    out_folder = Path(output_folder)
    out_folder.mkdir(parents=True, exist_ok=True)
    package_name = package_name or f"Assignment_{assignment_value}"
    package_name = arcpy.ValidateTableName(package_name, str(out_folder))
    gdb_name = package_name if package_name.lower().endswith(".gdb") else package_name + ".gdb"
    gdb = str(out_folder / gdb_name)
    if arcpy.Exists(gdb):
        raise ParameterValidationError(f"{tool}: output geodatabase already exists: {gdb}")

    sr = arcpy.Describe(assignment_boundary).spatialReference
    arcpy.management.CreateFileGDB(str(out_folder), gdb_name)
    arcpy.management.CreateFeatureDataset(gdb, base_dataset_name, sr)
    arcpy.management.CreateFeatureDataset(gdb, support_dataset_name, sr)
    base_ds = str(Path(gdb) / base_dataset_name)
    support_ds = str(Path(gdb) / support_dataset_name)

    boundary_lyr = arcpy.management.MakeFeatureLayer(assignment_boundary, "gpqa_assignment").getOutput(0)
    try:
        where = (
            f"{arcpy.AddFieldDelimiters(boundary_lyr, assignment_field)} = "
            f"{_sql_literal(assignment_value)}"
        )
        arcpy.management.SelectLayerByAttribute(boundary_lyr, "NEW_SELECTION", where)
        if int(arcpy.management.GetCount(boundary_lyr)[0]) == 0:
            raise ParameterValidationError(
                f"{tool}: no assignment boundary matched {assignment_field}={assignment_value!r}."
            )

        if editor_id is not None:
            existing = {f.name for f in arcpy.ListFields(boundary_lyr)}
            if editor_field not in existing:
                arcpy.management.AddField(boundary_lyr, editor_field, "TEXT", field_length=30)
            arcpy.management.CalculateField(
                boundary_lyr, editor_field, repr(str(editor_id)), "PYTHON3"
            )

        boundary_out = str(Path(base_ds) / boundary_output_name)
        arcpy.conversion.ExportFeatures(boundary_lyr, boundary_out)

        outputs = {"boundary": boundary_out, "support_layers": []}

        for spec in support_layers:
            in_fc = spec["input"]
            out_name = spec["output_name"]
            layer = arcpy.management.MakeFeatureLayer(in_fc, f"gpqa_{out_name}").getOutput(0)
            try:
                if spec.get("where_clause"):
                    arcpy.management.SelectLayerByAttribute(
                        layer, "NEW_SELECTION", spec["where_clause"]
                    )
                arcpy.management.SelectLayerByLocation(
                    layer,
                    spec.get("spatial_relationship", "INTERSECT"),
                    boundary_lyr,
                    selection_type="SUBSET_SELECTION" if spec.get("where_clause") else "NEW_SELECTION",
                )
                if editor_id is not None and spec.get("write_editor", True):
                    existing = {f.name for f in arcpy.ListFields(layer)}
                    if editor_field not in existing:
                        arcpy.management.AddField(layer, editor_field, "TEXT", field_length=30)
                    arcpy.management.CalculateField(
                        layer, editor_field, repr(str(editor_id)), "PYTHON3"
                    )
                if spec.get("title_case_field"):
                    tf = spec["title_case_field"]
                    _require_fields(arcpy, layer, [tf], tool)
                    with arcpy.da.UpdateCursor(layer, [tf]) as cur:
                        for row in cur:
                            if row[0]:
                                row[0] = str(row[0]).title()
                                cur.updateRow(row)
                if int(arcpy.management.GetCount(layer)[0]) > 0:
                    out_fc = str(Path(support_ds) / out_name)
                    arcpy.conversion.ExportFeatures(layer, out_fc)
                    outputs["support_layers"].append(out_fc)
            finally:
                arcpy.management.Delete(layer)

        if summary_uid_field:
            _require_fields(arcpy, boundary_lyr, [summary_uid_field], tool)
            summary = str(Path(gdb) / f"{package_name}_Summary")
            arcpy.analysis.Statistics(
                boundary_lyr, summary, [[summary_uid_field, "COUNT"]], [summary_uid_field]
            )
            outputs["summary_table"] = summary

    finally:
        arcpy.management.Delete(boundary_lyr)

    outputs["geodatabase"] = gdb
    return outputs

def CheckAssignmentPackage(
    geodatabase,
    *,
    required_feature_datasets=("basedata", "support_gis_layer"),
    required_datasets=None,
):
    tool = "CheckAssignmentPackage"
    require(geodatabase, "geodatabase", tool)
    arcpy = require_arcpy()
    if not arcpy.Exists(geodatabase):
        raise ParameterValidationError(f"{tool}: geodatabase does not exist: {geodatabase}")

    report = {"missing_feature_datasets": [], "missing_datasets": [], "present": []}
    for fd in required_feature_datasets or ():
        path = str(Path(geodatabase) / fd)
        if arcpy.Exists(path):
            report["present"].append(path)
        else:
            report["missing_feature_datasets"].append(fd)
    for ds in required_datasets or ():
        path = str(Path(geodatabase) / ds)
        if arcpy.Exists(path):
            report["present"].append(path)
        else:
            report["missing_datasets"].append(ds)
    report["ok"] = not report["missing_feature_datasets"] and not report["missing_datasets"]
    return report
