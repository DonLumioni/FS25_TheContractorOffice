"""0.1.10.0: the three desk computers take turns with The Contractor's lists. Run by boards.py, with its helpers."""
TURNS = "jobList supplies parts finances overheads home"; a = math.radians(16.0428)
FACES = {"officeDeskComputer": ((-.1, 1.03, .1510), 180, 0, .53, .30), "computer": ((0, 1.093, -.0673), 0, 0, .55, .326), "laptop": ((0, .88865 + .0045 * math.sin(a), -.1567 + .0045 * math.cos(a)), 0, 16.0428, .35, .218)}
for key, (at, turn, tilt, w_, h_) in FACES.items():
    x = get(f"xml/{key}.xml"); nl = "\r\n" if "\r\n" in x else "\n"; assert x.count("</officeLogo>") == 1 and x.count('type="officeLogo"') == 1, key
    x = x.replace('type="officeLogo"', 'type="officeLogoScreen"').replace("</officeLogo>", f'</officeLogo>{nl}    <officeBoard root="itemRoot">{nl}        <screen layouts="{TURNS}" minutes="5" translation="{j(at)}" turn="{turn}" tilt="{tilt}" width="{w_}" height="{h_}"/>{nl}    </officeBoard>')
    x, n = re.subn(r"<function>([^<]*?)\.?</function>", r"<function>\1. The screen changes every five minutes between live lists from The Contractor.</function>", x); assert n == 1, key; put(f"xml/{key}.xml", x)
swap("modDesc.xml", ("<version>0.1.9.9</version>", "<version>0.1.10.0</version>"), ("    </placeableTypes>", kind("officeLogoScreen", "officeColour", "officeLogo", "officeBoard") + "    </placeableTypes>"))
