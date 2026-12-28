"""0.1.22.0: the buildings move to The Contractors Yard, and the zip is now FS25_TheContractorsFurniture.zip. Run by buildings.py after batch21.py, or by split.py on a finished mod folder.
The ten buildings leave the shop here but keep their files, so the ones already placed on a farm stay there."""
MOVED = "officeBuilding officeMedium officeSmall shedOfficeSmall shedOfficeLarge openOfficeMedium openOfficeLarge chillOut openChill shedBootRoom".split()
for k in MOVED:
    t = get(f"xml/{k}.xml"); assert t.count("<showInStore>true<") == 1, k
    put(f"xml/{k}.xml", t.replace("<showInStore>true<", "<showInStore>false<"))
# the log burner also smokes from the pipe of the Yard's chill-out building
swap("scripts/PlaceableOfficeFire.lua",
     ('PlaceableOfficeFire.FLUES = { ["xml/chillOut.xml"] = { 1.28, 5.81, -3.41 } }',
      'PlaceableOfficeFire.FLUES = { ["/FS25_TheContractorsFurniture/xml/chillOut.xml"] = { 1.28, 5.81, -3.41 }, ["/FS25_TheContractorsYard/xml/chillOut.xml"] = { 1.28, 5.81, -3.41 } }'),
     ('building.rootNode ~= nil and building.baseDirectory == placeable.baseDirectory and string.sub', 'building.rootNode ~= nil and string.sub'))
swap("modDesc.xml", ("<version>0.1.21.0</version>", "<version>0.1.22.0</version>"), ("<title><en>The Contractor Office</en></title>", "<title><en>The Contractors Furniture</en></title>"),
     ('title="The Contractor Office"/>', 'title="The Contractors Furniture"/>'),
     ("Office, meeting room, staff room, kitchen and washroom furniture, plus wall dividers, a compatible add-on for The Contractor by Ozz.",
      "Furniture and decorations for a contractor's office, meeting room, staff room, kitchen and washroom. A compatible add-on for The Contractor by Ozz. The buildings are in The Contractors Yard."))

# the zip's new name: old saves find their items through OfficeRename.lua, and the folder for the player's own pictures has the new name
import os, shutil
AT = os.path.dirname(os.path.abspath(__file__))
put("scripts/OfficeRename.lua", open(f"{AT}/OfficeRename.lua", encoding="utf-8").read())
swap("modDesc.xml", ("    <extraSourceFiles>\n", '    <extraSourceFiles>\n        <sourceFile filename="scripts/OfficeRename.lua"/>\n'))
swap("scripts/PlaceableOfficeFire.lua",
     ('    schema:register(XMLValueType.BOOL, basePath .. "#isOut", "The fire is out", false)\n', '    schema:register(XMLValueType.BOOL, basePath .. "#isOut", "The fire is out", false)\n    OfficeRename.registerOldPath(schema, XMLValueType.BOOL, basePath, "#isOut", "The fire is out, saved under the mod\'s old name")\n'),
     ('PlaceableOfficeFire:loadFromXMLFile(xmlFile, key)\n', 'PlaceableOfficeFire:loadFromXMLFile(xmlFile, key)\n    key = OfficeRename.getSavedKey(xmlFile, key)\n'))
swap("scripts/PlaceableOfficeTv.lua",
     ('    schema:register(XMLValueType.INT, basePath .. "#channel", "The channel it is on, 0 for off", 1)\n', '    schema:register(XMLValueType.INT, basePath .. "#channel", "The channel it is on, 0 for off", 1)\n    OfficeRename.registerOldPath(schema, XMLValueType.INT, basePath, "#channel", "The channel, saved under the mod\'s old name")\n'),
     ('PlaceableOfficeTv:loadFromXMLFile(xmlFile, key)\n', 'PlaceableOfficeTv:loadFromXMLFile(xmlFile, key)\n    key = OfficeRename.getSavedKey(xmlFile, key)\n'),
     ("THE CONTRACTOR OFFICE - YOUR OWN", "THE CONTRACTORS FURNITURE - YOUR OWN"))
swap("scripts/PlaceableOfficeSeat.lua", ('PlaceableOfficeSeat:loadFromXMLFile(xmlFile, key)\n', 'PlaceableOfficeSeat:loadFromXMLFile(xmlFile, key)\n    key = OfficeRename.getSavedKey(xmlFile, key)\n'))
shutil.copyfile(f"{AT}/tvo_help.dds", f"{globals().get('MOD') or S}/images/art/tvo_help.dds")   # made by card22.py
