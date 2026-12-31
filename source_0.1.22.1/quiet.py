"""Furniture 0.1.22.1, on a copy of the unpacked 0.1.22.0. Argument: that folder.
The game's type simplePlaceable expects areas for grass, level ground, roof and AI, and writes four warnings for each piece without them.
Plain pieces of furniture get a type of their own without those parts, like the sofas and desks already have."""
import sys, glob, re
Y = sys.argv[1]; n = 0; known = {"storeData", "base", "placement", "i3dMappings"}
import xml.dom.minidom as md
for f in sorted(glob.glob(Y + "/xml/*.xml")):
    s = open(f, encoding="utf-8", newline="").read()
    if '<placeable type="simplePlaceable">' not in s: continue
    tags = {c.tagName for c in md.parseString(s.encode()).documentElement.childNodes if c.nodeType == 1}
    assert tags <= known, (f, tags - known)          # nothing that needs a part the new type does not have
    assert s.count('type="simplePlaceable"') == 1
    open(f, "w", encoding="utf-8", newline="").write(s.replace('type="simplePlaceable"', 'type="officePlain"')); n += 1
p = Y + "/modDesc.xml"; m = open(p, encoding="utf-8", newline="").read(); a = "    <placeableTypes>"; assert m.count(a) == 1
nl = "\r\n" if "\r\n" in m else "\n"
m = m.replace(a, a + nl + '        <type name="officePlain" parent="placeable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua"><specialization name="placement"/></type>')
m, k = re.subn(r"<version>0\.1\.22\.0</version>", "<version>0.1.22.1</version>", m); assert k == 1
open(p, "w", encoding="utf-8", newline="").write(m); md.parseString(m.encode()); print(n, "pieces")
