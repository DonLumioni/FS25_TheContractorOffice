"""0.1.22.0: the buildings move to The Contractors Yard. Run by buildings.py after batch21.py, or by split.py on a finished mod folder.
The ten buildings leave the shop here but keep their files, so the ones already placed on a farm stay there."""
MOVED = "officeBuilding officeMedium officeSmall shedOfficeSmall shedOfficeLarge openOfficeMedium openOfficeLarge chillOut openChill shedBootRoom".split()
for k in MOVED:
    t = get(f"xml/{k}.xml"); assert t.count("<showInStore>true<") == 1, k
    put(f"xml/{k}.xml", t.replace("<showInStore>true<", "<showInStore>false<"))
# the log burner also smokes from the pipe of the Yard's chill-out building
swap("scripts/PlaceableOfficeFire.lua",
     ('PlaceableOfficeFire.FLUES = { ["xml/chillOut.xml"] = { 1.28, 5.81, -3.41 } }',
      'PlaceableOfficeFire.FLUES = { ["/FS25_TheContractorOffice/xml/chillOut.xml"] = { 1.28, 5.81, -3.41 }, ["/FS25_TheContractorsYard/xml/chillOut.xml"] = { 1.28, 5.81, -3.41 } }'),
     ('building.rootNode ~= nil and building.baseDirectory == placeable.baseDirectory and string.sub', 'building.rootNode ~= nil and string.sub'))
swap("modDesc.xml", ("<version>0.1.21.0</version>", "<version>0.1.22.0</version>"), ("<title><en>The Contractor Office</en></title>", "<title><en>The Contractors Furniture</en></title>"),
     ('title="The Contractor Office"/>', 'title="The Contractors Furniture"/>'),
     ("Office, meeting room, staff room, kitchen and washroom furniture, plus wall dividers, a compatible add-on for The Contractor by Ozz.",
      "Furniture and decorations for a contractor's office, meeting room, staff room, kitchen and washroom. A compatible add-on for The Contractor by Ozz. The buildings are in The Contractors Yard."))
