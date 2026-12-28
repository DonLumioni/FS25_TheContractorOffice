"""Adds the planner, the clocking-in machine, the boot room and the outside area to the mod. Run by buildings.py after chill.py."""
import outdoor
def save_alpha(im, p):
    """DXT5 with mipmaps, stored upright like the pictures up() writes."""
    levels = []; n = im.width
    while n >= 1: b = io.BytesIO(); im.resize((max(n, 4),) * 2, Image.LANCZOS).save(b, "DDS", pixel_format="DXT5"); levels.append(b.getvalue()); n //= 2
    h = bytearray(levels[0][:128]); g = lambda o: int.from_bytes(h[o:o + 4], "little")
    for o, v in ((8, g(8) | 0x20000), (28, len(levels)), (108, g(108) | 0x400008)): h[o:o + 4] = v.to_bytes(4, "little")
    open(S + p, "wb").write(bytes(h) + b"".join(q[128:] for q in levels))
outdoor.BADGE = Image.open(f"{S}images/art/companyBadgeRound.dds").convert("RGBA").transpose(Image.FLIP_TOP_BOTTOM)
for n, fn in outdoor.ART.items(): up(fn(), f"images/art/{n}.dds")
for n, fn in outdoor.ALPHA.items(): save_alpha(fn(), f"images/art/{n}.dds")
FIRELIGHT = '<Light name="fireLight" nodeId="NODE" translation="0 0.95 0" clipDistance="60" type="point" color="2.2 0.86 0.25" emitDiffuse="true" emitSpecular="false" castShadowMap="false" range="8"/>\n'
WARDROBE = '    <wardrobe triggerNode="wardrobeTrigger"/>\n    <triggerMarkers>\n        <triggerMarker node="wardrobeTriggerIcon" filename="$data/shared/assets/marker/markerIconWardrobe.i3d"/>\n    </triggerMarkers>\n'
def seats(height, feet, places): return f'    <officeSeats height="{height:g}" feet="{feet:g}">\n' + "".join(f'        <seat translation="{a:g} {b:g}" turn="{t}"/>\n' for a, b, t in places) + "    </officeSeats>\n"
SEAT_SAYS = " Your Contractor staff sit here when they have nothing on."; q = outdoor.SIGN; lx, side = -1.06, .56
OUTSIDE = {                                      # kind, name, text, price, boxes to walk into, settings
    "staffPlanner": ("officeBoard", "Holiday and training planner", "A wall planner that fills itself in from The Contractor: who is on holiday or training over the next 14 days, and who is sick, on a job or in the workshop today.", 180, [((0, outdoor.PY, .02), (2.0, 1.21, .05))],
        f'    <officeBoard root="itemRoot" layout="planner" translation="0 {outdoor.PY} 0.0112" width="{outdoor.PW}" height="{outdoor.PH}"/>\n'),
    "clockingIn": ("officeBoard", "Clocking-in machine", "Shows the time and where each of your Contractor staff is. Their time cards move between the IN and OUT racks by themselves.", 260, [((0, 1.52, .07), (1.20, .78, .14))],
        '    <officeBoard root="itemRoot">\n' + f'        <screen layout="clock" translation="{j((outdoor.SCREEN[0], outdoor.SCREEN[1], outdoor.SCREEN[4]))}" width="{outdoor.SCREEN[2]}" height="{outdoor.SCREEN[3]}"/>\n        <screen layout="cards" translation="0 {outdoor.CY} {outdoor.RACK["z"]}" width="1.2" height="0.78"/>\n    </officeBoard>\n'),
    "coatPegs": ("officeWardrobe", "Coat pegs and boot bench", "Coats, a bench and a row of boots. Change clothes here.", 240, [((0, .24, .22), (2.5, .48, .43)), ((0, 1.42, .12), (2.5, 1.10, .24))], WARDROBE),
    "bootDrier": ("simplePlaceable", "Warm air boot drier", "Dries the team's boots after a wet day.", 220, [((0, 1.05, .12), (.62, 2.06, .24)), ((0, .08, .22), (.62, .16, .42))], ""),
    "firePit": ("officeFire", "Fire pit", "A ring of field stones with a fire that burns, smokes and lights up the yard at night.", 320, [((0, .17, 0), (1.45, .34, 1.45))], '    <officeFire flames="flames" smoke="smoke" light="fireLight" isOpen="true"/>\n'),
    "barbecue": ("officeFire", "Barbecue", "Burgers and sausages for the team, with glowing coals and a little smoke.", 240, [((0, .47, .06), (1.0, .94, .78))], '    <officeFire smoke="smoke" isOpen="true"/>\n'),
    "tyreTableLarge": ("simplePlaceable", "Tractor tyre table, large", "A big tractor tyre on its side with a round wooden top.", 140, [((0, .27, 0), (1.25, .53, 1.25)), ((0, .27, 0), (1.62, .53, .60)), ((0, .27, 0), (.60, .53, 1.62))], ""),
    "tyreTableSmall": ("simplePlaceable", "Tractor tyre table, small", "A tractor tyre on its side with a round wooden top.", 110, [((0, .215, 0), (.98, .43, .98)), ((0, .215, 0), (1.26, .43, .46)), ((0, .215, 0), (.46, .43, 1.26))], ""),
    "hayBaleSeat": ("officeSeat", "Hay bale seat with sheepskin", "A small bale with a sheepskin rug." + SEAT_SAYS, 45, [((0, .20, 0), (1.05, .40, .50))], seats(.44, .44, [(0, .06, 0)])),
    "picnicBench": ("officeSeat", "Picnic bench", "A larch picnic bench." + SEAT_SAYS, 160, [((0, .38, 0), (1.8, .76, .74)), ((0, .23, .69), (1.8, .46, .26)), ((0, .23, -.69), (1.8, .46, .26))], seats(.46, .37, [(-.42, .70, 180), (.42, -.70, 0), (.42, .70, 180), (-.42, -.70, 0)])),
    "yardSign": ("officeYardSign", "Company yard sign", "A large yard sign with your company logo and name from The Contractor.", 420, [((s * 1.55, 1.17, 0), (.16, 2.34, .16)) for s in (-1, 1)] + [((0, 1.62, 0), (2.94, 1.12, .07))],
        '    <officeLogo root="itemRoot">\n' + "".join(f'        <face shape="{a}" show="{b}" translation="{lx} {q["y"]} 0.0375" rotation="0 0 0" scale="{side} {side} 1"/>\n' for a, b in (("generic", "generic"), ("logo", "player"))) + f'    </officeLogo>\n    <officeAward root="itemRoot" translation="0.33 {q["y"]} 0.0375" rotation="0 0 0">\n'
        '        <line text="{firm}" height="0.17" size="0.19" width="1.95" materialNode="signGold"/>\n        <line text="Agricultural Contracting" height="-0.10" size="0.095" width="1.9" materialNode="signGold"/>\n        <line text="All visitors report to the office" height="-0.32" size="0.062" width="1.9" materialNode="signGold"/>\n    </officeAward>\n'),
}
for key, (kind_, name, says, price, boxes_, middle) in OUTSIDE.items():
    order, films = outdoor.ITEMS[key](); k = len(order); n = k; maps = []
    groups = list(films.items())
    for g_, _ in groups: maps.append((g_, f"0>0|{n}")); n += 1
    if key == "firePit": maps.append(("fireLight", f"0>0|{n}"))
    if key == "coatPegs": maps += [("wardrobeTrigger", "0>4"), ("wardrobeTriggerIcon", "0>5")]
    if key == "yardSign": maps.append(("signGold", f"0>0|{[p for p, _ in order].index('gilt')}"))
    part_item(key, order, outdoor.LOOKS, boxes_, groups, FIRELIGHT if key == "firePit" else None, trigger=((-1.25, 0, .25), (1.25, 2.2, 1.45), (0, .03, .95)) if key == "coatPegs" else None)
    put(f"xml/{key}.xml", settings(key, kind_, name, says, price, middle, maps)); icon(key)
# ---------- the lists on them: into the script of the boards ----------
bl = "scripts/PlaceableOfficeBoard.lua"
swap(bl, ("-- Drawing ----", open(HERE + "/board_staff.lua", encoding="utf-8").read() + "-- Drawing ----"),
     ('    elseif board.layout == "finances" then\n', '    elseif board.layout == "planner" then\n        items, pages = PlaceableOfficeBoard.getPlannerItems(farmId, board.width, board.height, board.page)\n    elseif board.layout == "clock" then\n        items, pages = PlaceableOfficeBoard.getClockItems(farmId), 1\n    elseif board.layout == "cards" then\n        items, pages = PlaceableOfficeBoard.getCardItems(farmId, board.width, board.height), 1\n    elseif board.layout == "finances" then\n'),
     ('(layout == "jobs" or layout == "notes") and "hand"', 'PlaceableOfficeBoard.BY_HAND[layout] and "hand"'), ("board.wait = near and PlaceableOfficeBoard.UPDATE_MS or 1000", "board.wait = near and (PlaceableOfficeBoard.UPDATE_SOONER[board.layout] or PlaceableOfficeBoard.UPDATE_MS) or 1000"),
     ("PlaceableOfficeBoard.DISTANCE = 35       -- metres\n", "PlaceableOfficeBoard.DISTANCE = 35       -- metres\nPlaceableOfficeBoard.UPDATE_SOONER = { clock = 1000, cards = 3000 }\nPlaceableOfficeBoard.BY_HAND = { jobs = true, notes = true, planner = true, cards = true }   -- the others are screens\n"),
     ("--   overheads the overheads in its Finances tab\n", "--   overheads the overheads in its Finances tab\n--   planner   its staff's holidays and training for the next 14 days\n--   clock     the clocking-in machine: the time, and where everyone is\n--   cards     the time cards beside it, in the IN and the OUT rack\n"), ('"jobs, notes, jobList, supplies, parts, finances or overheads"', '"jobs, notes, jobList, supplies, parts, finances, overheads, planner, clock or cards"'))
