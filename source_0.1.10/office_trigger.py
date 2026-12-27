"""The walk-up boxes of office.py, for an item whose model is made again."""
class Mesh:
    def __init__(self): self.V = []; self.T = []
    def grid(self, P, N, U, flip=False):
        """A sheet of points, rows by columns, facing its normals."""
        h, w = len(P), len(P[0]); b = len(self.V)
        for r in range(h):
            for c in range(w): self.V.append((tuple(P[r][c]), tuple(np.array(N[r][c], float) / np.linalg.norm(N[r][c])), tuple(U[r][c])))
        for r in range(h - 1):
            for c in range(w - 1):
                q = b + r * w + c
                for t in ((q, q + 1, q + w + 1), (q, q + w + 1, q + w)):
                    p = [np.array(self.V[v][0]) for v in t]; n = np.cross(p[1] - p[0], p[2] - p[0])
                    if np.linalg.norm(n) < 1e-10: continue
                    self.T.append(t if n @ sum(np.array(self.V[v][1]) for v in t) > 0 else (t[0], t[2], t[1]))
    def tidy(self):
        """Points no triangle uses crash the converter."""
        used = sorted({v for t in self.T for v in t}); k = {v: i for i, v in enumerate(used)}
        self.V = [self.V[v] for v in used]; self.T = [tuple(k[v] for v in t) for t in self.T]; return self

def trigger(key, w, z0, z1, kind, name="wardrobeTrigger", tag='<wardrobe triggerNode="wardrobeTrigger"/>', says="Change clothes here.", icon="Wardrobe", at=.95):
    """Adds an unseen box the player steps into, after the item's own parts so their order stays."""
    p = f"i3d/{key}.i3d"; t = get(p); m = Mesh(); h = 2.2; assert name not in t
    for ax in range(3):
        for s in (-1, 1):
            n = np.zeros(3); n[ax] = s; a, b = np.eye(3)[(ax + 1) % 3], np.eye(3)[(ax + 2) % 3]; half = np.array((w / 2, h / 2, (z1 - z0) / 2)); mid = np.array((0, h / 2, (z0 + z1) / 2))
            m.grid([[mid + (n + a * u + b * v) * half for u in (-1, 1)] for v in (-1, 1)], [[n] * 2] * 2, [[(0, 0)] * 2] * 2)
    sid, nid = (max(int(v) for v in re.findall(q, t)) + 1 for q in (r'shapeId="(\d+)"', r'nodeId="(\d+)"')); mat = re.search(r'<Shape name="collision"[^>]*materialIds="(\d+)"', t)[1]
    nl = "\r\n" if "\r\n" in t else "\n"; assert t.count("</Shapes>") == 1
    t = t.replace("</Shapes>", shape_xml(sid, name, m.V, m.T, True) + "</Shapes>"); i = t.rindex("</TransformGroup>")
    t = t[:i] + f'<Shape name="{name}" shapeId="{sid}" nodeId="{nid}" static="true" trigger="true" collisionFilterGroup="0x20000000" collisionFilterMask="0x100000" nonRenderable="true" castsShadows="false" receiveShadows="false" materialIds="{mat}"/>\n<TransformGroup name="{name}Icon" translation="0 0.03 {at}" nodeId="{nid + 1}"/>\n' + t[i:]; put(p, t)
    import xml.dom.minidom as md
    kids = lambda n: [c for c in n.childNodes if c.nodeType == 1]; top = kids(kids(md.parseString(t.encode("latin-1")).getElementsByTagName("Scene")[0])[0]); place = [c.getAttribute("name") for c in top].index(name)
    x = get(f"xml/{key}.xml"); x, n = re.subn(r'<placeable type="(\w+)">', f'<placeable type="{kind}">', x); assert n == 1
    for a, b in (("<i3dMappings>", tag + f'\n    <triggerMarkers>\n        <triggerMarker node="{name}Icon" filename="$data/shared/assets/marker/markerIcon{icon}.i3d"/>\n    </triggerMarkers>\n    <i3dMappings>'), ("</i3dMappings>", f'    <i3dMapping id="{name}" node="0>{place}"/>\n        <i3dMapping id="{name}Icon" node="0>{place + 1}"/>\n    </i3dMappings>'), ("<function>Contractor office furniture</function>", f"<function>Contractor office furniture. {says}</function>")): assert x.count(a) == 1, (key, a); x = x.replace(a, b)
    put(f"xml/{key}.xml", x)
