import arcpy
import pythonaddins
import os
import sys

editor = ''


class ComboBoxClass2(object):
    """Implementation for OrganizerPro_addin.combobox (ComboBox)"""
    
    def __init__(self):
        self.items = ['01','02','03','04','05','06','07','08','09','10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31','32','33','34','35','36']
        self.editable = True
        self.enabled = True
        self.dropdownWidth = 'WWWW'
        self.width = 'WWWW'
        
    def onSelChange(self, selection):
        pass
    def onEditChange(self, text):
        global editor
        editor = text
        if not editor =='':
            button.enabled = True
    def onFocus(self, focused):
        pass
    def onEnter(self):
        pass    
    def refresh(self):
        pass
   

class ButtonClass11(object):
    """Implementation for OrganizerPro_addin.button (Button)"""
    def __init__(self):
        self.enabled = False
        self.checked = False
    def onClick(self):
            arcpy.env.overwriteOutput = True

            #making sure there is a editor number

            if editor =='':
                pythonaddins.MessageBox('Please Select Your Editor Number', 'INFO', 0)
                sys.exit()
            elif len(editor)>2:
                pythonaddins.MessageBox('Editor must be two digit', 'INFO', 0)
                sys.exit()
                
            #checking working directory
                
            rootDirectory = pythonaddins.OpenDialog("Select Working Folder", button_caption = "Select")
            if not rootDirectory:
                pythonaddins.MessageBox('Please Select A Working Folder', 'INFO', 0)
                sys.exit()
            elif os.path.isdir(rootDirectory) == False:
                pythonaddins.MessageBox('Make sure you selected a folder', 'INFO', 0)
                sys.exit()   
    
            with pythonaddins.ProgressDialog as dialog:
                    dialog.title = "Processing.."
                    dialog.description = "Hi " + editor +", please wait while I process the data for you and do not clic cancel..."
                    dialog.animation = "Spiral"
                    
                    myMxd = arcpy.mapping.MapDocument("CURRENT")
                    df = myMxd.activeDataFrame

                    try:
                        location = arcpy.mapping.ListLayers(myMxd,'EA_Boundary',df)[0]
                        points = arcpy.mapping.ListLayers(myMxd,'landmark_field',df)[0]
                    except:
                        pythonaddins.MessageBox("Please make sure you have two layers called 'EA_Boundary' and 'landmark_field'", 'INFO', 0)
                        sys.exit()
                        
                    code_name = ''

                    dialog.progress = 10
                    with arcpy.da.SearchCursor(location, "zone_geo_code") as cur:
                         for i in cur:
                            code_name += i[0]
                            break
                    dialog.progress = 20
                    
                    spatial_ref = arcpy.Describe(location).spatialReference
                    
                    outpath = arcpy.CreatePersonalGDB_management(rootDirectory, "EA_"+code_name)
                    out_name = os.path.join(rootDirectory, "EA_"+code_name+".mdb")
                    arcpy.CreateFeatureDataset_management(out_name, "basedata",spatial_reference = spatial_ref)
                    out_ea = os.path.join(out_name,"basedata")
                    
                    arcpy.CreateFeatureDataset_management(out_name, "support_gis_layer",spatial_reference = spatial_ref)
                    out_landmark = os.path.join(out_name,"support_gis_layer")

                    #EA Boundary processing block

                    arcpy.MakeFeatureLayer_management(location, 'location_layer', "zone_geo_code = '"+code_name+"'")
                    with arcpy.da.SearchCursor('location_layer', "*") as cur:
                        if 'editor' not in cur.fields:
                            arcpy.AddField_management('location_layer',"editor","TEXT",field_length = 2)

                    with arcpy.da.UpdateCursor('location_layer', 'editor') as cursor:
                        for row in cursor:
                            row[0] = editor
                            cursor.updateRow(row)

                    #summery table processing block

                    location_sec = arcpy.FeatureClassToFeatureClass_conversion('location_layer', out_ea, 'EA_Boundary')
                    sum_loc = os.path.join(out_name, "EA_"+code_name+"_Summary.dbf")
                    arcpy.Statistics_analysis('location_layer', sum_loc,[["ea_uid", "COUNT"]],["ea_uid"])
                  
                    dialog.progress = 30

                    #landmark field processing block
                    
                    arcpy.MakeFeatureLayer_management(points, 'points_layer')
                    with arcpy.da.SearchCursor('points_layer', "*") as cur:
                        if 'editor' not in cur.fields:
                            arcpy.AddField_management('points_layer',"editor","TEXT",field_length = 2)
                            
                    dialog.progress = 40
                    
                    with arcpy.da.UpdateCursor('points_layer', 'editor') as cursor:
                        for row in cursor:
                            row[0] = editor
                            cursor.updateRow(row)

                    with arcpy.da.UpdateCursor('points_layer', 'LMNAME') as cursor:
                       for row in cursor:
                         if row[0]:  # check for value
                           row[0] = row[0].title()
                           cursor.updateRow(row)
                    arcpy.SelectLayerByLocation_management('points_layer', 'WITHIN', 'location_layer')
                    arcpy.FeatureClassToFeatureClass_conversion('points_layer', out_landmark, 'landmark_field')
                    r_ponts = arcpy.mapping.ListLayers(myMxd,'points_layer',df)[0]
                    r_ea = arcpy.mapping.ListLayers(myMxd,'location_layer',df)[0]
                    arcpy.mapping.RemoveLayer(df, r_ponts)
                    arcpy.mapping.RemoveLayer(df, r_ea)

                    dialog.progress = 50

                    arcpy.RefreshActiveView()
                    arcpy.RefreshTOC()
                    arcpy.RefreshCatalog(rootDirectory)

                    # road nerwork processing block 

                    try:
                        road_net = arcpy.mapping.ListLayers(myMxd,'road_network',df)[0]
                        arcpy.MakeFeatureLayer_management(road_net, 'road_layer')
                        with arcpy.da.SearchCursor('road_layer', "*") as cur:
                            if 'editor' not in cur.fields:
                                arcpy.AddField_management('road_layer',"editor","TEXT",field_length = 2)
                                
                        with arcpy.da.UpdateCursor('road_layer', 'editor') as cursor:
                            for row in cursor:
                                row[0] = editor
                                cursor.updateRow(row)
                        arcpy.SelectLayerByAttribute_management('road_layer', "NEW_SELECTION", where_clause="addi_rd = 1 OR"+" addi_rd = 2")
                        road_count = arcpy.GetCount_management('road_layer')
                        if int(road_count[0])>0:
                            arcpy.FeatureClassToFeatureClass_conversion('road_layer', out_landmark, 'road_network')
                        r_road = arcpy.mapping.ListLayers(myMxd,'road_layer',df)[0]
                        arcpy.mapping.RemoveLayer(df, r_road)
                        
                        arcpy.RefreshActiveView()
                        arcpy.RefreshTOC()
                        arcpy.RefreshCatalog(rootDirectory)
                    except:
                        pythonaddins.MessageBox("Could not process 'road_network'. Make sure you have a layer called 'road_network'", 'INFO', 0)
                    
                    dialog.progress = 80
                    
                    #river network processing block
                    
                    try:
                        river_net = arcpy.mapping.ListLayers(myMxd,'river_network',df)[0]
                    except:
                        pythonaddins.MessageBox("Could not process 'river_network'. Make sure you have a layer called 'river_network'", 'INFO', 0)
                        sys.exit()
                        
                    arcpy.MakeFeatureLayer_management(river_net, 'river_layer')
                    with arcpy.da.SearchCursor('river_layer', "*") as cur:
                        if 'editor' not in cur.fields:
                            arcpy.AddField_management('river_layer',"editor","TEXT",field_length = 2)

                    with arcpy.da.UpdateCursor('river_layer', 'editor') as cursor:
                            for row in cursor:
                                row[0] = editor
                                cursor.updateRow(row)

                    dialog.progress = 60
                    arcpy.SelectLayerByAttribute_management('river_layer', "NEW_SELECTION", where_clause="addi_kl = 1 OR"+" addi_kl = 2")
                    dialog.progress = 70
                    river_count = arcpy.GetCount_management('river_layer')
                    if int(river_count[0])>0:
                           arcpy.FeatureClassToFeatureClass_conversion('river_layer', out_landmark, 'river_network')
                    r_river = arcpy.mapping.ListLayers(myMxd,'river_layer',df)[0]
                    arcpy.mapping.RemoveLayer(df, r_river)

                    dialog.progress = 90
                    arcpy.RefreshActiveView()
                    arcpy.RefreshTOC()
                    arcpy.RefreshCatalog(rootDirectory)
                    dialog.progress = 100

        

        
            

      


