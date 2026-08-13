from pathlib import Path
import difflib

def _norm(value):
    if value is None:
        return ""
    return str(value).strip().upper()

def _normalized_frame(frame):
    return frame.fillna("").apply(lambda col: col.map(_norm))

def compare_uid_frames(
    source_a,
    source_b,
    uid_field,
    *,
    compare_fields=None,
):
    """
    Pure-Python dataframe comparison.
    """
    a = _normalized_frame(source_a)
    b = _normalized_frame(source_b)
    if uid_field not in a.columns or uid_field not in b.columns:
        raise KeyError(f"UID field {uid_field!r} must exist in both tables.")

    dup_a = sorted(a.loc[a[uid_field].duplicated(False), uid_field].unique().tolist())
    dup_b = sorted(b.loc[b[uid_field].duplicated(False), uid_field].unique().tolist())
    set_a, set_b = set(a[uid_field]), set(b[uid_field])
    report = {
        "rows_a": len(a),
        "rows_b": len(b),
        "duplicate_uid_a": dup_a,
        "duplicate_uid_b": dup_b,
        "missing_in_b": sorted(set_a - set_b),
        "missing_in_a": sorted(set_b - set_a),
        "field_mismatches": [],
    }

    if compare_fields:
        common = sorted((set_a & set_b) - {""})
        idx_a = a.drop_duplicates(uid_field).set_index(uid_field)
        idx_b = b.drop_duplicates(uid_field).set_index(uid_field)
        for uid in common:
            for field in compare_fields:
                if field not in idx_a.columns or field not in idx_b.columns:
                    raise KeyError(f"Compare field {field!r} must exist in both tables.")
                va, vb = idx_a.at[uid, field], idx_b.at[uid, field]
                if va != vb:
                    report["field_mismatches"].append(
                        {"uid": uid, "field": field, "a": va, "b": vb}
                    )
    return report
