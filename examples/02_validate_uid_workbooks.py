import gis_production_qa as gpq

report = gpq.ValidateUIDWorkbooks(
    workbook_a=r"D:\ICMS.xlsx",
    workbook_b=r"D:\MDB.xlsx",
    sheet_a="EnumerationArea",
    sheet_b="MDB",
    uid_field="EA_UID",
    filters_a={"UPAZILA_THANA_NAME": "SAVAR", "ZONE_CODE": "01"},
    filters_b={"UPAZILA_THANA_NAME": "SAVAR", "ZONE_NO": "01"},
    compare_fields=["DISTRICT_CODE", "UPAZILA_THANA_CODE"],
)
print(report["missing_in_b"])
