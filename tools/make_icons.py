"""Hand-written vector icons for the web game (owner 2026-11-30: "vẽ icon bằng vector").

  python tools/make_icons.py          -> assets/icons/<name>.svg  (+ design/icons_preview.html to look at them)

One look for every icon: a single ink outline of fixed width, flat fills, one darker shade per colour, no white shine.
Colours come from PAL only. Every icon is a 64x64 box. Edit a shape here and re-run; never edit the .svg files by hand.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "icons"
SW = 3.6                     # outline width in a 64 box (the same for every line of every icon)
PAL = {                      # base, shade
    "ink": "#14202b",
    "cream": ("#fbf1dc", "#e6d1ac"),
    "gold": ("#ffc23a", "#df8f1a"),
    "red": ("#f0533e", "#b8342a"),
    "blue": ("#3a8fc2", "#24618c"),
    "green": ("#5cc489", "#348f5d"),
    "slate": ("#7a8894", "#525f6b"),
    "brown": ("#a8683f", "#7a4528"),
    "pink": ("#ff9a8a", "#e2705f"),
}
INK = PAL["ink"]


def b(c):  # base colour
    return PAL[c][0]


def s(c):  # shade colour
    return PAL[c][1]


def shape(d, fill, shade=None, shade_d=None, uid=[0]):
    """A filled shape with the standard outline. shade_d is drawn in the shade colour, clipped to the shape."""
    uid[0] += 1
    out = f'<path d="{d}" fill="{b(fill)}"/>'
    if shade_d:   # any shade request = crescent of shade on the lower right (same for every icon)
        cid = f"c{uid[0]}"
        out += (f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})">'
                f'<path d="{d}" fill="{s(shade or fill)}"/><path d="{d}" fill="{b(fill)}" transform="translate(-3.2 -4)"/></g>')
    return out + f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round"/>'


def line(d, w=SW, color=INK):
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'


def dot(x, y, r, color=INK):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>'


def circle_d(x, y, r):
    return f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0z"


def ellipse_d(x, y, rx, ry):
    return f"M{x - rx} {y}a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0z"


def paw(x, y, k, pad="red"):
    """Toe beans + main pad, centred near (x, y), scale k."""
    o = shape(f"M{x - 7 * k} {y + 3 * k}c0-5 {3 * k}-8 {7 * k}-8s{7 * k} {3 * k} {7 * k} 8c0 4-{3 * k} {5 * k}-{7 * k} {5 * k}s-{7 * k}-1-{7 * k}-{5 * k}z", pad)
    for dx, dy in ((-8, -6), (-3, -11), (3, -11), (8, -6)):
        o += shape(circle_d(x + dx * k, y + dy * k, 2.8 * k), pad)
    return o


def cat_face(cx=32, cy=36, fur="cream", patch=True, mouth="smile"):
    o = ""
    for sgn in (-1, 1):  # ears
        ex = cx + sgn * 14
        o += shape(f"M{cx + sgn * 6} {cy - 15}L{ex + sgn * 4} {cy - 26}L{ex + sgn * 3} {cy - 6}z", fur, shade_d=f"M{ex} {cy - 30}h{sgn * 20}v40h{-sgn * 20}z")
        o += f'<path d="M{cx + sgn * 9} {cy - 15}L{ex + sgn * 2.5} {cy - 21}L{ex + sgn * 2} {cy - 11}z" fill="{b("pink")}"/>'
    face = ellipse_d(cx, cy, 21, 17)
    shade = f"M0 {cy + 7}h64v40H0z"
    o += shape(face, fur, shade_d=shade)
    if patch:
        cid = "fp"
        o += f'<clipPath id="{cid}"><path d="{face}"/></clipPath><path d="M{cx + 4} {cy - 20}c10 0 20 6 20 16c-6 2-14-2-20-16z" fill="{b("slate")}" clip-path="url(#{cid})"/>'
        o += line(face)
    o += dot(cx - 8, cy - 1, 2.6) + dot(cx + 8, cy - 1, 2.6)
    o += f'<path d="M{cx - 2.2} {cy + 4}h4.4l-2.2 2.4z" fill="{INK}" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>'
    if mouth == "smile":
        o += line(f"M{cx - 5} {cy + 8}q2.5 3 5 0q2.5 3 5 0", 2.6)
    for sgn in (-1, 1):
        o += line(f"M{cx + sgn * 13} {cy + 4}l{sgn * 9} -1.5M{cx + sgn * 13} {cy + 8}l{sgn * 9} 1.5", 2.2)
    return o


ICONS = {}

# ---- navigation bar ----
ICONS["nav_home"] = '<g transform="translate(32 34) scale(1.12) translate(-32 -34)">' + (
    shape("M15 30h34v24a2 2 0 0 1-2 2H17a2 2 0 0 1-2-2z", "cream", shade_d="M38 20h20v40H38z")
    + shape("M41 12h7v14h-7z", "red", shade_d="M45 8h8v20h-8z")
    + shape("M6 33L32 10l26 23a3 3 0 0 1-4 4L32 18 10 37a3 3 0 0 1-4-4z", "red", shade_d="M32 0h32v40H32z")
    + shape("M26 56V44a6 6 0 0 1 12 0v12z", "blue", shade_d="M32 30h10v30H32z")
    + dot(35, 50, 1.6, b("gold"))
) + "</g>"
ICONS["nav_cat"] = cat_face()
arm = lambda rot: (f'<g transform="rotate({rot} 32 36)">'
                   + shape("M27 62V32h10v30z", "cream", shade_d=1)
                   + shape(ellipse_d(32, 24, 11, 10), "cream", shade_d=1)
                   + line("M27.5 16.5v5M32 15.5v5M36.5 16.5v5", 2.4)
                   + line("M27 12l-1-3.5M32 11v-4M37 12l1-3.5", 2.4) + "</g>")
ICONS["nav_fight"] = arm(-30) + arm(30) + line("M32 4v5M23 7l3 4M41 7l-3 4", 3.2, b("red"))
ICONS["nav_online"] = (
    shape(circle_d(32, 32, 25), "blue", shade_d="M34 0h40v64H34z")
    + f'<clipPath id="gl"><path d="{circle_d(32, 32, 25)}"/></clipPath><g clip-path="url(#gl)">'
    + shape("M15 20c5-5 13-6 17-2s0 9-5 10-4 7-9 8-8-3-8-8 2-5 5-8z", "green", shade_d=1)
    + shape("M37 37c5-2 11 0 12 5s-3 10-8 11-8-2-8-7 1-7 4-9z", "green", shade_d=1)
    + shape("M40 14c4-1 9 2 10 6s-3 5-6 4-7-8-4-10z", "green", shade_d=1) + "</g>"
    + line(circle_d(32, 32, 25))
)
ICONS["nav_shop"] = (
    shape(circle_d(32, 34, 24), "gold", shade_d="M0 40h64v30H0z")
    + line(circle_d(32, 34, 18), 2.4, PAL["brown"][1])
    + f'<g fill="{PAL["brown"][1]}"><path d="M25 38c0-4 3-6 7-6s7 2 7 6c0 3-3 4-7 4s-7-1-7-4z"/>'
    + "".join(f'<circle cx="{x}" cy="{y}" r="2.6"/>' for x, y in ((24, 31), (29, 26), (35, 26), (40, 31))) + "</g>"
)

# ---- move slots (skills) ----
slash = lambda x: shape(f"M{x} 54C{x - 2} 38 {x + 6} 22 {x + 22} 8c-8 14-12 28-14 44z", "red", shade_d=f"M{x + 8} 0h30v64h-30z")
ICONS["sk_claw"] = slash(8) + slash(20) + slash(32)
star4 = "M32 6l6 18 18 8-18 8-6 18-6-18-18-8 18-8z"
ICONS["sk_dart"] = (f'<g transform="rotate(20 32 32)">' + shape(star4, "slate", shade_d="M32 32h40v40H32zM-8 -8h40v40H-8z")
                    + shape(circle_d(32, 32, 5), "cream") + "</g>")
ICONS["sk_dash"] = (line("M4 26h16M8 34h14M4 42h16", 3.6, b("gold"))
                    + shape(ellipse_d(40, 34, 17, 16), "cream", shade_d="M0 42h64v30H0z")
                    + shape("M33 40c0-4 3-7 7-7s7 3 7 7-3 6-7 6-7-2-7-6z", "pink")
                    + "".join(shape(circle_d(x, y, 2.6), "pink") for x, y in ((31, 31), (36, 26), (44, 26), (49, 31))))
ICONS["sk_roar"] = (
    shape(ellipse_d(26, 34, 19, 17), "gold", shade_d="M0 42h64v30H0z")
    + shape("M14 20L12 6l10 7zM38 20l2-14-10 7z", "gold")
    + dot(19, 28, 2.4) + dot(33, 28, 2.4)
    + shape("M16 36h20c0 8-4 13-10 13s-10-5-10-13z", "red", shade_d="M0 44h64v20H0z")
    + f'<path d="M19 36l2 4 2-4M29 36l2 4 2-4" fill="{b("cream")}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
    + line("M48 26q5 8 0 16M54 20q9 14 0 28", 3.6)
)
ICONS["sk_nap"] = (
    shape("M36 10a22 22 0 1 0 18 34A18 18 0 0 1 36 10z", "gold", shade_d="M0 40h64v30H0z")
    + line("M40 22h8l-8 9h8", 3.2) + line("M50 10h6l-6 7h6", 2.8)
    + shape("M44 40h5v-5h6v5h5v6h-5v5h-6v-5h-5z", "green")
)
ICONS["sk_ghost"] = (
    shape("M12 58V30a20 20 0 0 1 40 0v28l-6-5-7 5-7-5-7 5-7-5z", "cream", shade_d="M38 0h30v70H38z")
    + shape("M14 22l2-14 10 8zM50 22l-2-14-10 8z", "cream")
    + dot(25, 32, 3) + dot(39, 32, 3) + line("M28 40q4 3 8 0", 2.6)
)
ICONS["sk_poison"] = (
    shape("M26 8h12v6h-12z", "brown", shade_d="M32 0h10v20H32z")
    + shape("M27 14h10v10c9 3 15 10 15 18a20 20 0 0 1-40 0c0-8 6-15 15-18z", "cream")
    + f'<clipPath id="fl"><path d="M27 14h10v10c9 3 15 10 15 18a20 20 0 0 1-40 0c0-8 6-15 15-18z"/></clipPath>'
    + f'<g clip-path="url(#fl)"><path d="M0 38q8-4 16 0t16 0 16 0 16 0V70H0z" fill="{b("green")}"/><path d="M36 30h30v40H36z" fill="{s("green")}" opacity=".55"/></g>'
    + line("M27 14h10v10c9 3 15 10 15 18a20 20 0 0 1-40 0c0-8 6-15 15-18z")
    + dot(26, 47, 2.6, INK) + dot(38, 47, 2.6, INK) + line("M28 53h8", 2.4)
    + f'<circle cx="40" cy="40" r="2.4" fill="{b("cream")}" stroke="{INK}" stroke-width="1.6"/>'
)
ICONS["sk_shield"] = (
    shape("M32 5l22 8v16c0 15-9 26-22 30C19 55 10 44 10 29V13z", "gold", shade_d="M32 0h40v70H32z")
    + shape("M32 12l15 5.5v12c0 10-6 18-15 21-9-3-15-11-15-21v-12z", "blue", shade_d="M32 0h40v70H32z")
    + paw(32, 36, 0.8, "cream")
)

# ---- accessories (drawn on top of the cat photo; centre of the box = centre of the item) ----
ICONS["acc_glasses"] = (
    line("M28 30q4-4 8 0", 3.6) + line("M4 28h6M54 28h6", 3.6)
    + shape(circle_d(19, 32, 11), "slate", shade_d="M0 33h64v20H0z")
    + shape(circle_d(45, 32, 11), "slate", shade_d="M0 33h64v20H0z")
)
ICONS["acc_glasses"] = ICONS["acc_glasses"].replace(b("slate"), "#26323d").replace(s("slate"), "#151d25")
ICONS["acc_bow"] = (
    shape("M30 32L8 18c-3-2-5 0-5 3v22c0 3 2 5 5 3z", "red", shade_d="M0 34h64v20H0z")
    + shape("M34 32l22-14c3-2 5 0 5 3v22c0 3-2 5-5 3z", "red", shade_d="M0 34h64v20H0z")
    + shape("M26 26h12a3 3 0 0 1 3 3v6a3 3 0 0 1-3 3H26a3 3 0 0 1-3-3v-6a3 3 0 0 1 3-3z", "red", "red", "M0 33h64v10H0z")
)
ICONS["acc_band"] = (
    shape("M50 30l10-6-2 8 4 6-12-2z", "blue", shade_d="M0 33h64v20H0z")
    + shape("M3 26h50v12H3z", "blue", shade_d="M0 33h64v10H0z")
    + shape("M20 24h18v16H20z", "slate", shade_d="M30 0h20v64H30z")
    + dot(24, 32, 1.6) + dot(34, 32, 1.6)
)
ICONS["acc_horns"] = (
    shape("M10 46c-2-14 0-28 8-36 0 10 4 20 10 28z", "red", shade_d="M0 38h64v30H0zM16 0h20v64H16z")
    + shape("M54 46c2-14 0-28-8-36 0 10-4 20-10 28z", "red", shade_d="M0 38h64v30H0zM48 0h20v64H48z")
)
ICONS["acc_halo"] = (
    f'<path d="{ellipse_d(32, 32, 28, 10)}{ellipse_d(32, 32, 19, 5)}" fill="{b("gold")}" fill-rule="evenodd"/>'
    + f'<clipPath id="ha"><path d="{ellipse_d(32, 32, 28, 10)}{ellipse_d(32, 32, 19, 5)}" clip-rule="evenodd"/></clipPath>'
    + f'<path d="M0 34h64v20H0z" fill="{s("gold")}" clip-path="url(#ha)"/>'
    + line(ellipse_d(32, 32, 28, 10)) + line(ellipse_d(32, 32, 19, 5))
)
ICONS["acc_crown"] = (
    shape("M8 46L5 18l14 12 13-18 13 18 14-12-3 28z", "gold", shade_d="M0 40h64v30H0zM44 0h30v64H44z")
    + shape("M8 46h48v8H8z", "gold", "gold", "M0 50h64v10H0z")
    + shape(circle_d(5, 17, 3.2), "gold") + shape(circle_d(32, 11, 3.6), "gold") + shape(circle_d(59, 17, 3.2), "gold")
    + shape("M32 30l5 6-5 6-5-6z", "blue")
    + shape(circle_d(18, 40, 2.8), "red") + shape(circle_d(46, 40, 2.8), "red")
)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, body in ICONS.items():
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="256" height="256">'
               f'<g transform="translate(32 32) scale(.92) translate(-32 -32)">{body}</g></svg>\n')
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    cells = "".join(f'<figure><img src="../assets/icons/{n}.svg"><figcaption>{n}</figcaption></figure>' for n in ICONS)
    small = "".join(f'<img class="s" src="../assets/icons/{n}.svg">' for n in ICONS)
    (ROOT / "design" / "icons_preview.html").write_text(
        "<!doctype html><meta charset=utf-8><style>body{margin:0;padding:24px;background:#f6ecd2;font:12px system-ui;color:#14202b}"
        "main{display:grid;grid-template-columns:repeat(7,150px);gap:14px}figure{margin:0;text-align:center}figure img{width:128px;height:128px}"
        ".row{margin-top:18px;padding:12px;background:#0d3247;border-radius:12px;display:flex;gap:10px;flex-wrap:wrap}.s{width:34px;height:34px}</style>"
        f"<main>{cells}</main><div class=row>{small}</div><div class=row style='background:#f6ecd2;border:3px solid #14202b'>{small}</div>",
        encoding="utf-8")
    print(len(ICONS), "icons ->", OUT)


if __name__ == "__main__":
    main()
