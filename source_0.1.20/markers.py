"""The mod's own walk-up markers: a glowing ring with a symbol, as the game has them for a workshop or a wardrobe. Run by buildings.py after batch16.py.
marker(name, y, r): i3d/marker<Name>.i3d, its ring r wide and y above the item. The script of the item turns it to the player."""
from PIL import ImageDraw, ImageFilter
def mark_music(d, n):
    """Two joined notes."""
    q = lambda *p: [(x * n, y * n) for x, y in p]
    for x, y in ((.385, .660), (.615, .610)): im = Image.new("L", (n, n)); ImageDraw.Draw(im).ellipse([(x - .078) * n, (y - .056) * n, (x + .078) * n, (y + .056) * n], fill=255); im = im.rotate(20, center=(x * n, y * n)); d.bitmap((0, 0), im, fill=255)
    d.rectangle(q((.425, .355), (.458, .650)), fill=255); d.rectangle(q((.655, .305), (.688, .600)), fill=255); d.polygon(q((.425, .335), (.688, .278), (.688, .362), (.425, .419)), fill=255)
MARKS = {"Music": mark_music}
def marker(name, y, r, n=512):
    big = n * 2; m = Image.new("L", (big, big)); d = ImageDraw.Draw(m); d.ellipse([.075 * big, .075 * big, .925 * big, .925 * big], outline=255, width=int(.030 * big)); MARKS[name](d, big)
    m = m.resize((n, n), Image.LANCZOS); a = np.asarray(m, float) / 255; soft_ = np.asarray(m.filter(ImageFilter.GaussianBlur(n * .028)), float) / 255; y_, x_ = np.mgrid[0:n, 0:n] / n - .5; disc = np.clip((.42 - np.hypot(x_, y_)) / .01, 0, 1)
    alpha = np.clip(a + soft_ * .75 + disc * .10, 0, 1); c = np.array((214, 236, 96.)) * (1 - a[:, :, None]) + np.array((252, 255, 214.)) * a[:, :, None]; save_alpha(Image.fromarray(np.dstack([c, 255 * alpha]).clip(0, 255).astype("uint8"), "RGBA"), f"images/art/marker{name}.dds")
    M = dc.new()["m"]; [dc.quad(M, [(-s * r, y - r, s * .001), (s * r, y - r, s * .001), (s * r, y + r, s * .001), (-s * r, y + r, s * .001)], [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, s)) for s in (1, -1)]
    f = f"../images/art/marker{name}.dds"; mat = '<Material name="markerMat" materialId="1" alphaBlending="true" emissiveColor="1 1 1 1" specularColor="0 1 0"><Texture fileId="1"/><Emissivemap fileId="1"/></Material>\n'
    put(f"i3d/marker{name}.i3d", scene(f"marker{name}", f'<File fileId="1" filename="{f}"/>\n', mat, shape_xml(1, "ring", M.V, M.T, True), '<Shape name="ring" nodeId="2" shapeId="1" materialIds="1" castsShadows="false" receiveShadows="false" clipDistance="30"/>\n')); unshape(f"marker{name}")
marker("Music", .60, .15)
