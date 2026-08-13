import gis_production_qa as gpq

result = gpq.CreateAssignmentPackage(
    assignment_boundary=r"C:\GIS\Production.gdb\EA_Boundary",
    assignment_field="zone_geo_code",
    assignment_value="010203",
    output_folder=r"D:\Assignments",
    editor_id="07",
    summary_uid_field="ea_uid",
    support_layers=[
        {
            "input": r"C:\GIS\Production.gdb\landmark_field",
            "output_name": "landmark_field",
            "spatial_relationship": "WITHIN",
            "title_case_field": "LMNAME",
        },
        {
            "input": r"C:\GIS\Production.gdb\road_network",
            "output_name": "road_network",
            "where_clause": "addi_rd = 1 OR addi_rd = 2",
        },
        {
            "input": r"C:\GIS\Production.gdb\river_network",
            "output_name": "river_network",
            "where_clause": "addi_kl = 1 OR addi_kl = 2",
        },
    ],
)
print(result["geodatabase"])
