"""The tidy-up of 28 December: one door sign with a choice of wording, and the items Stampy picked are taken out of the shop. Run by buildings.py at the very end.
A hidden item keeps its files, so the ones already placed on a farm stay there."""
sys.path.append("/home/user/w/award"); argv_, sys.argv = sys.argv, ["/home/user/w/award/signs.py", "/home/user/donlumioni/fs25_thecontractoroffice", "/home/user/w/be/new/office"]; import signs; sys.argv = argv_
WORDS = [("Office", "Office"), ("Briefing", "Briefing"), ("Staff", "Staff room"), ("Toilet", "Toilet"), ("Contracting", "Contracting")]
def plate19(key, says):
    if key == "Toilet": return signs.moved(signs.toilet(.40), 1.86)
    return signs.moved(signs.words(says, .36 if key == "Contracting" else .22)[0], 2.19 if key == "Contracting" else 1.91)
if __name__ == "__main__":
    groups = [(k, [(f"{n}{k}", m, n) for n, m in plate19(k, t).items() if m.T]) for k, t in WORDS]
    part_item("doorSign", [], dict(plate=signs.PAL["plate"], ink=signs.PAL["ink"]), [((0, 1.95, -.009), (.60, .30, .012))], groups)
    put("xml/doorSign.xml", settings("doorSign", "officeSign", "Door sign", "A printed door sign. Choose the wording: Office, Briefing, Staff room, Toilet or Contracting.", 15,
        '    <officeWordingConfigurations title="Wording">\n' + "".join(f'        <officeWordingConfiguration name="{t}" saveId="officeWording{k}"' + (' isDefault="true"' if i == 0 else "") + "/>\n" for i, (k, t) in enumerate(WORDS)) + "    </officeWordingConfigurations>\n"
        '    <officeSign>\n' + "".join(f'        <plate node="plate{k}"/>\n' for k, _ in WORDS) + "    </officeSign>\n", [(f"plate{k}", f"0>0|{i}") for i, (k, _) in enumerate(WORDS)])); icon("doorSign")
    HIDDEN = ("firePit barbecue hayBaleSeat toolChest workBench oilStore jukebox receptionDesk partsCounter wallPanel wallPanelShort wallPanelWindow wallPanelDoor wallBrick wallBrickShort wallBrickWindow wallBrickDoor "
              "tableRound tableRoundWood tableSix tableSolid tableBoardroom officeDesk officeDeskCorner computer laptop tyreTable sideTable fridge cooker sinkUnit baseUnit worktop kettleUnit microwaveUnit weatherScreen floorTv noticeboard "
              "wallSolid wallShort wallWindow wallDoor screenLow toiletCubicle cupboard ppeStation workwearRack wallPicturesTwo wallPicturesYard signOffice signBriefing signStaff signToilet signContracting").split()
    for k in HIDDEN:
        t = get(f"xml/{k}.xml"); assert t.count("<showInStore>") == 1, k; put(f"xml/{k}.xml", re.sub(r"<showInStore>\w+<", "<showInStore>false<", t))
    put("scripts/PlaceableOfficeSign.lua", open(f"{HERE}/PlaceableOfficeSign.lua", encoding="utf-8").read())
    swap("modDesc.xml", ("<version>0.1.18.0</version>", "<version>0.1.19.0</version>"), ("    <storeItems>\n", '    <storeItems>\n        <storeItem xmlFilename="xml/doorSign.xml"/>\n'),
         ("    </placeableSpecializations>\n", new("Sign") + "    </placeableSpecializations>\n"), ("    </placeableTypes>\n", own("officeSign", "officeSign") + "    </placeableTypes>\n"))
    print("hidden", len(HIDDEN))
