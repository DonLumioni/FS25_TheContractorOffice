"""0.1.8.1: the farm's own staff names on the locker doors. Arguments: repository folder, mod folder (changed in place)."""
import sys, os, re, math, numpy as np
from PIL import Image
R, S = os.path.abspath(sys.argv[1]), sys.argv[2].rstrip("/") + "/"
get = lambda p: open(S + p, encoding="utf-8").read().replace("\r\n", "\n")
def put(p, t): open(S + p, "w", encoding="utf-8").write(t)
def swap(p, *pairs):
    t = get(p)
    for a, b in pairs: assert t.count(a) == 1, (p, t.count(a), a[:80]); t = t.replace(a, b)
    put(p, t)
SRC = open("live.py").read(); FLIP = Image.FLIP_TOP_BOTTOM; import io; exec(SRC[SRC.index("def save_dds("):SRC.index("SQ = ")])
# the printed names go, "PPE STATION" stays; the file is stored upside down
im = Image.open(S + "images/art/staffLabels.dds").convert("RGB").transpose(FLIP); assert im.size == (512, 512)
im.paste(im.getpixel((8, 40)), (0, 0, 512, 380)); save_dds(im, "images/art/staffLabels.dds")
# middle and turn of each tag: the numbers of lockers() in models_0.0.12/staff.py, moved back .25
LW, LH, LD = .42, 1.85, .48; h = LH - .12; dh = h - .014; w = LW - .014; y = .12 + h / 2 + dh / 2 - .27; OUT = .0165 + .0018; a = 1.85; TAGS = []
for i in range(3):
    cx = (i - 1) * LW
    if i < 2: TAGS.append(((cx, y, LD + .010 - .25 + OUT), 0))
    else:                                                                  # the open door
        hx, hz = cx + LW / 2 - .007, LD + .010 - .25; TAGS.append(((hx - w / 2 * math.cos(a) + OUT * math.sin(a), y, hz + w / 2 * math.sin(a) + OUT * math.cos(a)), math.degrees(a)))
lines = "".join(f'        <line text="{{staff{i + 1}}}" translation="{p[0]:.4f} {p[1]:.4f} {p[2]:.4f}" rotation="0 {r:.3f} 0" height="0" size="0.022" width="0.128"/>\n' for i, (p, r) in enumerate(TAGS))
swap("xml/lockers.xml", ('<placeable type="officeLogo">', '<placeable type="officeTrophies">'), ("    <i3dMappings>\n", f'    <officeAward root="itemRoot">\n{lines}    </officeAward>\n    <i3dMappings>\n'))
swap("scripts/PlaceableOfficeAward.lua",
  ("-- Writes engraved text on awards. In each <line>:\n", "-- Writes text on awards and name tags. In each <line>:\n"),
  ("--            first year\n", "--            first year\n--   {staff1} the name of the farm's first worker in The Contractor, {staff2} the\n--            second and so on; left blank when there are fewer\n-- A line with its own translation and rotation stands by itself.\n"),
  ('"Text, with {title}, {firm} or {year}")\n', '"Text, with {title}, {firm}, {year} or {staff1}")\n    schema:register(XMLValueType.STRING, key .. ".line(?)#translation", "Middle of this line, if not on the plaque")\n    schema:register(XMLValueType.STRING, key .. ".line(?)#rotation", "x y z in degrees, with a translation")\n'),
  ('''    -- turned about the upright axis by its own node, then tilted
    local turn, root = createTransformGroup("plaqueTurn"), createTransformGroup("plaqueText")
    link(parent, turn)
    link(turn, root)
    local rx, ry, rz = numbers(self.xmlFile:getValue("placeable.officeAward#rotation"))
    setTranslation(turn, numbers(self.xmlFile:getValue("placeable.officeAward#translation")))
    setRotation(turn, 0, math.rad(ry), 0)
    setRotation(root, math.rad(rx), 0, math.rad(rz))
''', '''    -- turned about the upright axis by its own node, then tilted
    local function plaque(translation, rotation)
        local turn, root = createTransformGroup("plaqueTurn"), createTransformGroup("plaqueText")
        link(parent, turn)
        link(turn, root)
        local rx, ry, rz = numbers(rotation)
        setTranslation(turn, numbers(translation))
        setRotation(turn, 0, math.rad(ry), 0)
        setRotation(root, math.rad(rx), 0, math.rad(rz))
        return root
    end
    local root = plaque(self.xmlFile:getValue("placeable.officeAward#translation"), self.xmlFile:getValue("placeable.officeAward#rotation"))
'''),
  ('''        table.insert(award.lines, { text =''', '''        local translation = self.xmlFile:getValue(key .. "#translation")
        table.insert(award.lines, { root = translation ~= nil and plaque(translation, self.xmlFile:getValue(key .. "#rotation")) or root,
            text ='''),
  ('''    g_messageCenter:subscribe(MessageType.PLAYER_CREATED, self.updateOfficeAward, self)
''', '''    g_messageCenter:subscribe(MessageType.PLAYER_CREATED, self.updateOfficeAward, self)
    -- The Contractor sends this when its data changes, such as after a hire
    if MessageType.TC_DATA_UPDATED ~= nil then
        g_messageCenter:subscribe(MessageType.TC_DATA_UPDATED, self.updateOfficeAward, self)
    end
'''),
  ('''-- Last year as the plaques show it''', '''-- The names of the farm's own workers in The Contractor, without agency
-- temps, always in the same order.
function PlaceableOfficeAward.getStaffNames(farmId)
    local names = {}
    local contractor = g_currentMission.TheContractor
    local staff = contractor ~= nil and contractor.Staff or nil
    if farmId == nil or farmId == 0 or staff == nil or staff.getPermanentRoster == nil then
        return names
    end
    local ok, roster = pcall(staff.getPermanentRoster, staff, farmId)
    if ok and type(roster) == "table" then
        table.sort(roster, function(a, b)
            return (a.id or 0) < (b.id or 0)
        end)
        for _, worker in ipairs(roster) do
            table.insert(names, tostring(worker.name or ""))
        end
    end
    return names
end

-- Last year as the plaques show it'''),
  ("function PlaceableOfficeAward.fillIn(text, firm, year)", "function PlaceableOfficeAward.fillIn(text, firm, year, staff)"),
  ('''    return (string.gsub(text, "{(%a+)}", values))''', '''    text = string.gsub(text, "{staff(%d+)}", function(number)
        return staff[tonumber(number)] or ""
    end)
    return (string.gsub(text, "{(%a+)}", values))'''),
  ('''    local signature = firm .. "\\n" .. (year or "")
''', '''    local staff = PlaceableOfficeAward.getStaffNames(farmId)
    local signature = firm .. "\\n" .. (year or "") .. "\\n" .. table.concat(staff, "\\n")
'''),
  ("    local function write(text, height, size, room, material)\n", "    local function write(root, text, height, size, room, material)\n"),
  ("            link(award.root, node)\n", "            link(root, node)\n"), ("root = root, overlay = overlay", "overlay = overlay"),
  ("        write(PlaceableOfficeAward.fillIn(line.text, firm, year), ", "        write(line.root, PlaceableOfficeAward.fillIn(line.text, firm, year, staff), "))
