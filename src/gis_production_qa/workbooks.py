from pathlib import Path
import pandas as pd
from .uid import compare_uid_frames
from .validation import require, validate_field_mapping, ParameterValidationError

def ValidateUIDWorkbooks(
    workbook_a,
    workbook_b,
    *,
    sheet_a,
    sheet_b,
    uid_field,
    filters_a=None,
    filters_b=None,
    compare_fields=None,
):
    """
    Cross-validate UID records between two Excel workbooks.
    Filters are dictionaries of field -> expected value.
    """
    tool = "ValidateUIDWorkbooks"
    for name, value in {
        "workbook_a": workbook_a,
        "workbook_b": workbook_b,
        "sheet_a": sheet_a,
        "sheet_b": sheet_b,
        "uid_field": uid_field,
    }.items():
        require(value, name, tool)
    pa, pb = Path(workbook_a), Path(workbook_b)
    if not pa.is_file():
        raise ParameterValidationError(f"{tool}: workbook_a does not exist: {pa}")
    if not pb.is_file():
        raise ParameterValidationError(f"{tool}: workbook_b does not exist: {pb}")

    a = pd.read_excel(pa, sheet_name=sheet_a)
    b = pd.read_excel(pb, sheet_name=sheet_b)

    def apply_filters(df, filters, label):
        if not filters:
            return df
        if not isinstance(filters, dict):
            raise ParameterValidationError(f"{tool}: '{label}' must be a dictionary.")
        out = df.copy()
        for field, expected in filters.items():
            if field not in out.columns:
                raise ParameterValidationError(f"{tool}: filter field {field!r} not found in {label}.")
            out = out[out[field].fillna("").astype(str).str.strip().str.upper() ==
                      str(expected).strip().upper()]
        return out

    a = apply_filters(a, filters_a, "filters_a")
    b = apply_filters(b, filters_b, "filters_b")
    return compare_uid_frames(a, b, uid_field, compare_fields=compare_fields)
