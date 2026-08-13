\
"""Spreadsheet cross-validator based on the later EA UID Checker source."""
from pathlib import Path
import pandas as pd


def normalized(frame):
    return frame.fillna('').apply(lambda col: col.astype(str).str.strip().str.upper())


def validate(icms_path, mdb_path, upazila_name, zone_number):
    icms_path, mdb_path = Path(icms_path), Path(mdb_path)
    if not icms_path.is_file() or not mdb_path.is_file():
        raise FileNotFoundError('Both ICMS and MDB workbook paths are required.')
    mdb_sheet = mdb_path.stem
    mdb = normalized(pd.read_excel(mdb_path, sheet_name=mdb_sheet))
    icms = normalized(pd.read_excel(icms_path, sheet_name='EnumerationArea'))
    up_mdb, up_icms, zone = upazila_name.title().upper(), upazila_name.upper(), str(zone_number).upper()
    mdb_subset = mdb[(mdb['UPAZILA_THANA_NAME'] == up_mdb) & (mdb['ZONE_NO'] == zone)].copy()
    icms_subset = icms[(icms['UPAZILA_THANA_NAME'] == up_icms) & (icms['ZONE_CODE'] == zone)].copy()
    report = {
        'mdb_rows': len(mdb_subset),
        'icms_rows': len(icms_subset),
        'mdb_duplicate_ea_uid': sorted(mdb_subset.loc[mdb_subset['EA_UID'].duplicated(False), 'EA_UID'].unique().tolist()),
        'icms_duplicate_ea_uid': sorted(icms_subset.loc[icms_subset['EA_UID'].duplicated(False), 'EA_UID'].unique().tolist()),
        'missing_in_icms': sorted(set(mdb_subset['EA_UID']) - set(icms_subset['EA_UID'])),
        'missing_in_mdb': sorted(set(icms_subset['EA_UID']) - set(mdb_subset['EA_UID'])),
    }
    return report
