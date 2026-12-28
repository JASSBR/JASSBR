#!/usr/bin/env python3
"""Draws every animation of the profile README, in dark and light. Run: python3 build.py

Needs pycairo and Fira Sans. Text becomes outlines: GitHub blocks web fonts inside images.
The un-animated state of each scene is its final state, so reduced motion still tells the story.
"""
import cairo, pathlib

OUT = pathlib.Path(__file__).parent / "assets"
# ok is the brand orange; yes and no keep their usual green and red because they carry meaning in ClaimFlow
THEMES = {
    "dark": dict(bg="#0d1117", fg="#f0f6fc", mute="#9198a1", line="#3d444d", ok="#ff5c1a", on="#240900", yes="#2ec866", onyes="#04210f", no="#ff7b6b", hold="#9ec5ff", eye="#f0f6fc", pupil="#0d1117", city="#4a5461", lamp="#ffb38a", tile="#f0f6fc", tilefg="#0d1117"),
    "light": dict(bg="#ffffff", fg="#0a0a0a", mute="#59636e", line="#c4ccd4", ok="#d4400a", on="#ffffff", yes="#009036", onyes="#ffffff", no="#d63a26", hold="#3d7be0", eye="#ffffff", pupil="#0a0a0a", city="#aeb8c2", lamp="#d4400a", tile="#0a0a0a", tilefg="#ffffff"),
}
HEAVY, BOLD, MED = "Fira Sans Heavy", "Fira Sans SemiBold", "Fira Sans Medium"


def outline(s, size, font):
    """Path data of `s` with its baseline at 0,0, and its advance width."""
    d, x = "", 0
    for ch in s:  # a fresh context per letter: cairo drops glyphs that start far outside the surface
        ctx = cairo.Context(cairo.SVGSurface(None, 10, 10))
        ctx.select_font_face(font); ctx.set_font_size(size)
        ctx.text_path(ch)
        for k, p in ctx.copy_path():
            d += "MLCZ"[k] + " ".join(f"{v + (0 if n % 2 else x):.1f}".removesuffix(".0") for n, v in enumerate(p))
        x += ctx.text_extents(ch).x_advance
    return d, x


def text(s, x, y, size, fill, font=MED, anchor="start", extra=""):
    d, w = outline(s, size, font)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    return f'<path transform="translate({x:.1f} {y})" fill="{fill}" d="{d}" {extra}/>'


def save(name, w, h, css, body):
    for theme, c in THEMES.items():
        style = f"{css(c)}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"
        (OUT / f"{name}-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><style>{style}</style>{body(c)}</svg>\n')


# --- Hero: the letters carry a road; each one is replaced while the traffic keeps moving -------------------------
SIZE, DECK, GROUND = 280, 52, 261
letters, x = [], 0
for ch in "YASSIR":
    d, w = outline(ch, SIZE, HEAVY); letters.append((d, x)); x += w + 10
SHIFT = (1000 - x + 10) / 2


def hero(c):
    cars, x = "", 0
    for label, ok in [("GET /orders", 0), ("200", 1), ("POST /quotes", 0), ("GET /customers", 0), ("201", 1), ("GET /invoices", 0), ("200", 1)]:
        d, w = outline(label, 17, BOLD)
        cars += (f'<g transform="translate({x:.0f} {DECK - 38})"><rect width="{w + 26:.0f}" height="32" rx="16" fill="{c["ok"] if ok else c["bg"]}" stroke="{c["ok"] if ok else c["mute"]}" stroke-width="2"/>'
                 f'<path transform="translate(13 22)" fill="{c["on"] if ok else c["fg"]}" d="{d}"/></g>')
        x += w + 26 + 34
    scale = 1000 / x  # one lane is exactly 1000 wide, so the loop has no seam
    lane = f'<g transform="scale({scale:.4f})" transform-origin="0 {DECK - 6}">{cars}</g>'
    pillars = ""
    for i, (d, lx) in enumerate(letters):
        pillars += f'<g transform="translate({lx + SHIFT:.1f} {GROUND})"><path class="old" style="animation-delay:{.9 + i * .95:.2f}s" d="{d}"/><path class="new" style="animation-delay:{1.25 + i * .95:.2f}s" d="{d}"/></g>'
    return (f'<clipPath id="g"><rect width="1000" height="{GROUND + 4}"/></clipPath>'
            f'<g clip-path="url(#g)"><g class="lane">{lane}<g transform="translate(-1000)">{lane}</g></g>{pillars}</g>'
            f'<rect y="{DECK}" width="1000" height="12" rx="6" fill="{c["fg"]}"/><rect y="{GROUND + 3}" width="1000" height="3" rx="1.5" fill="{c["line"]}"/>')


save("hero", 1000, 274, lambda c: f"""
.lane{{animation:go 16s linear infinite}}@keyframes go{{to{{transform:translateX(1000px)}}}}
.old{{fill:none;stroke:{c['mute']};stroke-width:3;stroke-dasharray:9 7;opacity:0;animation:out .5s cubic-bezier(.6,0,.9,.4) backwards}}
@keyframes out{{from{{opacity:1;transform:none}}99%{{opacity:1}}to{{opacity:1;transform:translateY(230px)}}}}
.new{{fill:{c['fg']};animation:in 1.1s cubic-bezier(.16,1,.3,1) backwards}}
@keyframes in{{from{{transform:translateY(230px);fill:{c['ok']}}}60%{{transform:none;fill:{c['ok']}}}}}""", hero)


# --- Lyon: the Saône and the Rhône meet, and so do .NET and Angular -----------------------------------------------
def lyon(c):
    G = 112  # ground of the skyline
    def box(x, w, h): return f"M{x} {G}v{-h}h{w}v{h}z"
    fourviere = box(352, 72, 34) + f"M364 {G - 34}l24-17 24 17z" + "".join(box(x, 11, 58) + f"M{x - 2} {G - 58}h15l-3-9h-9z" for x in (346, 364, 401, 419))
    tower = f"M452 {G}l9-44 3-40h2l3 40 9 44h-6l-7-26-7 26z"
    houses = "".join(box(x, 26, h) + f"M{x - 2} {G - h}l15-12 15 12z" for x, h in ((486, 26), (513, 34), (622, 30), (649, 22)))
    crayon = box(552, 28, 72) + f"M552 {G - 72}l14-22 14 22z"
    incity = f"M590 {G}v-84l24-14v98zM600 {G - 90}v-20h3v18z"
    lights = [(358, 98), (374, 92), (388, 98), (402, 92), (417, 98), (498, 98), (525, 92), (560, 60), (571, 76), (560, 92), (598, 48), (607, 66), (598, 84), (634, 96), (661, 100)]
    glow = "".join(f'<circle class="glow" style="animation-delay:{-(i * 7 % 15) * .3:.1f}s" cx="{x}" cy="{y}" r="3.4" fill="{c["lamp"]}"/>' for i, (x, y) in enumerate(lights))
    saone, rhone = "M-20 176C300 176 480 226 480 440", "M1020 176C700 176 520 226 520 440"
    river = ""
    for d, col, side in ((saone, c["hold"], 1), (rhone, c["ok"], -1)):
        river += f'<path d="{d}" fill="none" stroke="{col}" stroke-width="38"/>'
        for k, (shift, delay) in enumerate(((-11, 0), (0, -2.1), (11, -3.7))):  # three ripples: a single centre line reads as a road
            river += f'<path class="flow" style="animation-delay:{delay}s" transform="translate({-side * shift} {shift})" d="{d}" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity="{(.75, .45, .6)[k]}"/>'
    return (f'<linearGradient id="fade" x2="0" y2="1"><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="sea" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="420"><rect width="1000" height="420" fill="url(#fade)"/></mask>'
            f'<g transform="translate(0 34)"><g transform="translate(-162 -36) scale(1.32)"><path d="{fourviere + tower + houses + crayon + incity}" fill="{c["city"]}"/>{glow}</g><g mask="url(#sea)">{river}</g>'
            + text("Lyon", 500, 186, 82, c["fg"], HEAVY, "middle")
            + text(".NET", 0, 146, 50, c["fg"], HEAVY) + text("Angular", 1000, 146, 50, c["fg"], HEAVY, "end")
            + text("la Saône", 0, 222, 24, c["mute"]) + text("le Rhône", 1000, 222, 24, c["mute"], MED, "end")
            + text("full", 440, 380, 50, c["fg"], HEAVY, "end") + text("stack", 560, 380, 50, c["fg"], HEAVY) + "</g>")


save("lyon", 1000, 454, lambda c: """
.flow{stroke-dasharray:70 90 26 64;animation:flow 6s linear infinite}@keyframes flow{from{stroke-dashoffset:250}to{stroke-dashoffset:0}}
.glow{animation:glow 4.5s ease-in-out infinite}@keyframes glow{0%,to{opacity:1}50%{opacity:.15}}""", lyon)


# --- Career: a road whose stretches are as long as the jobs --------------------------------------------------------
STOPS = [(70, 322, 11, "Mobiblanc", "Casablanca, 2022", "API backend"), (262, 252, 20, "DEKRA", "Casablanca, 2022 à 2025", ".NET et Angular en production"),
         (668, 322, 12, "Ornisec", "Rennes, 2025", "Python et React"), (872, 252, 14, "Ouiactive", "Lyon, 2025 à 2026", "Next.js et Node.js")]


def road():
    """The path, and the share of its length at which each stop sits."""
    d, lengths = f"M{STOPS[0][0]} {STOPS[0][1]}", [0]
    for (x0, y0, *_), (x1, y1, *_) in zip(STOPS, STOPS[1:]):
        m = (x0 + x1) / 2; d += f"C{m} {y0} {m} {y1} {x1} {y1}"
        pts = [((1 - t) ** 3 * x0 + 3 * (1 - t) ** 2 * t * m + 3 * (1 - t) * t * t * m + t ** 3 * x1,
                (1 - t) ** 3 * y0 + 3 * (1 - t) ** 2 * t * y0 + 3 * (1 - t) * t * t * y1 + t ** 3 * y1) for t in (i / 200 for i in range(201))]
        lengths.append(lengths[-1] + sum(((a - e) ** 2 + (b - f) ** 2) ** .5 for (a, b), (e, f) in zip(pts, pts[1:])))
    return d, [round(100 * v / lengths[-1], 2) for v in lengths]


ROAD, SHARE = road()
WHEN = [6, 20, 48, 64]  # % of the loop at which the traveller reaches each stop


def career(c):
    out = text("Mon parcours", 0, 52, 58, c["fg"], HEAVY)
    out += f'<path d="{ROAD}" fill="none" stroke="{c["line"]}" stroke-width="12" stroke-linecap="round"/><path class="done" pathLength="100" d="{ROAD}" fill="none" stroke="{c["ok"]}" stroke-width="12" stroke-linecap="round"/>'
    for i, (x, y, rad, name, where, what) in enumerate(STOPS):
        big = name == "DEKRA"; left = 0 if i == 0 else x - (rad if i < 3 else 88)
        top = y - 100 if i % 2 else y + 60  # high stops carry their label above the road, low stops below
        out += f'<circle cx="{x}" cy="{y}" r="{rad + 7}" fill="{c["bg"]}" stroke="{c["line"]}" stroke-width="5"/><circle class="st st{i}" cx="{x}" cy="{y}" r="{rad}" fill="{c["ok"]}"/>'
        out += text(name, left, top, 50 if big else 34, c["fg"], HEAVY) + text(where, left, top + 32, 24, c["mute"])
        out += text(what, left, top + 62, 24, c["fg"], BOLD)
    return out + f'<circle class="me" r="10" fill="{c["fg"]}"/>'


def career_css(c):
    legs = list(zip(WHEN, SHARE))
    css = ".done,.me,.st{animation:9s ease-in-out infinite}.done{stroke-dasharray:100 200;animation-name:done}.me{offset-path:path('" + ROAD + "');offset-distance:100%;animation-name:me}"
    css += "@keyframes done{0%{stroke-dashoffset:100;opacity:1}" + "".join(f"{w}%,{w + 4}%{{stroke-dashoffset:{100 - v};opacity:1}}" for w, v in legs) + "94%{stroke-dashoffset:0;opacity:1}98%{stroke-dashoffset:0;opacity:0}99%,to{stroke-dashoffset:100;opacity:0}}"
    css += "@keyframes me{0%{offset-distance:0%;opacity:0}" + "".join(f"{w}%,{w + 4}%{{offset-distance:{v}%;opacity:1}}" for w, v in legs) + "94%{offset-distance:100%;opacity:1}98%{offset-distance:100%;opacity:0}99%,to{offset-distance:0%;opacity:0}}"
    css += ".st{transform-box:fill-box;transform-origin:center}" + "".join(
        f".st{i}{{animation-name:st{i}}}@keyframes st{i}{{0%,{w - 1}%{{transform:scale(0)}}{w + 2}%{{transform:scale(1.35)}}{w + 5}%,94%{{transform:none}}98%,to{{transform:scale(0)}}}}" for i, w in enumerate(WHEN))
    return css


save("parcours", 1000, 456, career_css, career)


# --- Strengths: four posters, each one acting out its title --------------------------------------------------------
def strengths(c):
    ink, paper = "#240900", "#ffffff"
    def tile(x, y, w, fill, fg, lines, art, stroke=""):
        t = "".join(text(l, 30, 206 - 42 * (len(lines) - 1 - i), 40, fg, HEAVY) for i, l in enumerate(lines))
        return f'<g transform="translate({x} {y})"><rect width="{w}" height="236" rx="30" fill="{fill}" {stroke}/>{art}{t}</g>'
    wall = "".join(f'<rect x="{32 + i * 66}" y="{30 + j * 50}" width="58" height="42" rx="9" fill="none" stroke="{ink}" stroke-width="3" stroke-dasharray="6 5" opacity=".55"/>'
                   f'<rect class="brick" style="animation-delay:{(i + j * 8) * .16:.2f}s" x="{32 + i * 66}" y="{30 + j * 50}" width="58" height="42" rx="9" fill="{ink}"/>' for j in (0, 1) for i in range(8))
    scribble = '<path class="mess" pathLength="100" d="M34 78C60 10 92 130 118 62S70 34 96 92s88-92 70-28-62 40-30 12 78 60 62-18" fill="none" stroke="#0a1a33" stroke-width="7" stroke-linecap="round"/>'
    neat = "".join(f'<path class="neat" style="animation-delay:{i * .18:.2f}s" pathLength="100" d="M236 {42 + i * 26}h{w}" stroke="#0a1a33" stroke-width="10" stroke-linecap="round"/>' for i, w in enumerate((122, 88, 108)))
    checks = "".join(f'<circle cx="{58 + i * 82}" cy="66" r="32" fill="none" stroke="{c["tilefg"]}" stroke-width="4" opacity=".35"/><g class="tick" style="animation-delay:{i * .5:.1f}s"><circle cx="{58 + i * 82}" cy="66" r="34" fill="{c["ok"]}"/><path d="M{43 + i * 82} 67l10 11 20-22" fill="none" stroke="{c["on"]}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></g>' for i in range(4))
    ship = f'<path d="M44 74H400" stroke="{c["line"]}" stroke-width="7" stroke-linecap="round"/>'
    ship += "".join(f'<circle cx="{x}" cy="74" r="9" fill="{c["bg"]}" stroke="{c["mute"]}" stroke-width="4"/>{text(l, x, 118, 23, c["mute"], BOLD, "middle")}' for x, l in ((60, "idée"), (170, "code"), (285, "tests")))
    ship += f'<circle class="go" cx="60" cy="74" r="15" fill="{c["ok"]}"/><rect class="sw" x="404" y="40" width="136" height="68" rx="34" fill="{c["ok"]}"/><circle class="knob" cx="506" cy="74" r="26" fill="{paper}"/>'
    return (text("Mes points forts", 0, 52, 58, c["fg"], HEAVY)
            + tile(0, 84, 592, "#ff5c1a", ink, ["Moderniser sans casser"], wall)
            + tile(608, 84, 392, "#9ec5ff", "#0a1a33", ["Comprendre", "le métier"], scribble + neat)
            + tile(0, 336, 392, c["tile"], c["tilefg"], ["Rendre fiable"], checks)
            + tile(409.5, 337.5, 589, c["bg"], c["fg"], ["Livrer jusqu’au bout"], ship, f'stroke="{c["line"]}" stroke-width="3"'))


save("points-forts", 1000, 574, lambda c: f"""
.brick,.tick{{transform-box:fill-box;transform-origin:center;animation:pop 8s infinite backwards}}
@keyframes pop{{0%{{transform:scale(0)}}4%{{transform:scale(1.12)}}6%,88%{{transform:none}}92%,to{{transform:scale(0)}}}}
.mess{{stroke-dasharray:100 200;animation:mess 8s ease-in-out infinite}}
@keyframes mess{{0%{{stroke-dashoffset:100}}22%,to{{stroke-dashoffset:0}}}}
.neat{{stroke-dasharray:100 200;animation:neat 8s ease-in-out infinite backwards}}
@keyframes neat{{0%,28%{{stroke-dashoffset:101}}42%,88%{{stroke-dashoffset:0}}94%,to{{stroke-dashoffset:101}}}}
.go{{opacity:0;animation:go 8s ease-in-out infinite}}
@keyframes go{{0%,4%{{transform:none;opacity:1}}14%,20%{{transform:translateX(110px);opacity:1}}30%,36%{{transform:translateX(225px);opacity:1}}46%{{transform:translateX(370px);opacity:1}}47%,97%{{transform:translateX(370px);opacity:0}}98%{{transform:none;opacity:0}}to{{transform:none;opacity:1}}}}
.sw{{animation:sw 8s infinite}}@keyframes sw{{0%,46%{{fill:{c['line']}}}50%,92%{{fill:{c['ok']}}}96%,to{{fill:{c['line']}}}}}
.knob{{animation:kn 8s ease-in-out infinite}}@keyframes kn{{0%,46%{{transform:translateX(-68px)}}50%,92%{{transform:none}}96%,to{{transform:translateX(-68px)}}}}""", strengths)


# --- Skills: one click travels through every layer of an application and comes back ------------------------------
LAYERS = [("Interface", ["Angular", "TypeScript", "React", "Next.js"]), ("Backend", ["C#", ".NET", "ASP.NET Core", "Node.js"]),
          ("Données", ["SQL Server", "PostgreSQL", "EF Core"]), ("Livraison", ["Docker", "CI/CD", "Azure", "Kubernetes"])]


def skills(c):
    out = f'<path d="M22 52V424" stroke="{c["line"]}" stroke-width="5" stroke-linecap="round"/>'
    for i, (name, techs) in enumerate(LAYERS):
        y = 12 + i * 114
        out += f'<circle cx="22" cy="{y + 48}" r="9" fill="{c["bg"]}" stroke="{c["mute"]}" stroke-width="4"/><rect class="r r{i}" x="62" y="{y}" width="936" height="96" rx="24" fill="{c["ok"]}" fill-opacity=".1" stroke="{c["line"]}" stroke-width="3"/>'
        out += text(name, 90, y + 61, 40, c["fg"], HEAVY)
        x = 318
        for t in techs:
            d, w = outline(t, 28, BOLD)
            out += f'<path transform="translate({x:.0f} {y + 58})" fill="{c["fg"]}" d="{d}"/>'
            x += w + 42
    out += f'<circle class="ball" cx="22" cy="60" r="16" fill="{c["ok"]}"/>'
    return text("Ce que je sais faire", 0, 52, 58, c["fg"], HEAVY) + f'<g transform="translate(0 84)">{out}</g>'


def lit(i, c):  # same timing as ball(): on layer i at 5+11i on the way down, 85-11i on the way back
    off, on = f"{{fill-opacity:0;stroke:{c['line']}}}", f"{{fill-opacity:.2;stroke:{c['ok']}}}"
    down, back = 5 + 11 * i, 85 - 11 * i
    middle = "" if i == len(LAYERS) - 1 else f"{down + 9}%,{back - 3}%{off}"  # the last layer stays lit while the ball turns round
    return f"@keyframes r{i}{{0%,{down - 3}%{off}{down}%,{down + 6}%{on}{middle}{back}%,{back + 6}%{on}{back + 9}%,to{off}}}.r{i}{{animation-name:r{i}}}"


def ball():
    stops = [(5 + 11 * i, i) for i in range(4)] + [(85 - 11 * i, i) for i in (3, 2, 1, 0)]
    return "@keyframes ball{0%{transform:none}" + "".join(f"{t}%,{t + 6}%{{transform:translateY({114 * i}px)}}" for t, i in stops) + "to{transform:none}}"


save("competences", 1000, 546, lambda c: ".r,.ball{animation:9s ease-in-out infinite}.ball{animation-name:ball}" + ball() + "".join(lit(i, c) for i in range(4)), skills)


# --- Ledgerline: everything moves, the balance does not ----------------------------------------------------------
def ledger(c):
    coins = "".join(f'<circle r="8" class="coin {"ab" if i % 2 else "ba"}" style="animation-delay:{-i * .23:.2f}s"/>' for i in range(14))
    nodes = "".join(
        f'<clipPath id="{n}"><circle cx="{x}" cy="190" r="56"/></clipPath><g clip-path="url(#{n})"><rect class="lv {n}" x="{x - 56}" y="190" width="112" height="120" fill="{c["ok"]}" opacity=".35"/></g>'
        f'<circle cx="{x}" cy="190" r="56" fill="none" stroke="{c["fg"]}" stroke-width="4"/>{text(n, x, 198, 25, c["fg"], BOLD, "middle")}'
        for n, x in (("Alice", 60), ("Bob", 480)))
    return (text("Ledgerline", 0, 52, 58, c["fg"], HEAVY) + f'<g fill="{c["ok"]}">{coins}</g><circle r="10" class="held" fill="{c["hold"]}"/>' + nodes
            + f'<clipPath id="total"><rect x="590" y="150" width="410" height="80" rx="24"/></clipPath><g clip-path="url(#total)"><rect x="590" y="150" width="410" height="80" fill="{c["ok"]}" fill-opacity=".3"/>'
            + f'<rect class="part" x="180" y="150" width="615" height="80" fill="{c["ok"]}"/></g>'
            + text("Alice", 614, 199, 27, c["on"], BOLD) + text("Bob", 976, 199, 27, c["fg"], BOLD, "end")
            + text("L’argent bouge, le total jamais.", 1000, 48, 25, c["mute"], MED, "end"))


save("ledgerline", 1000, 290, lambda c: """
.coin,.held{offset-rotate:0deg;animation:run 3.22s linear infinite}
.ab,.held{offset-path:path("M116 168C200 96 340 96 424 168")}.ba{offset-path:path("M424 212C340 284 200 284 116 212")}
@keyframes run{from{offset-distance:0%}to{offset-distance:100%}}
.held{offset-distance:50%;animation:hold 7s ease-in-out infinite}
@keyframes hold{0%{offset-distance:0%}25%,70%{offset-distance:50%}95%,to{offset-distance:100%}}
.part{animation:part 4s ease-in-out infinite alternate}@keyframes part{from{transform:translateX(95px)}to{transform:translateX(-95px)}}
.lv{animation:lv 4s ease-in-out infinite alternate}.Bob{animation-direction:alternate-reverse}
@keyframes lv{from{transform:translateY(-34px)}to{transform:translateY(28px)}}""", ledger)


# --- Comptoir: every new price (green) lands on the old one (ring) -----------------------------------------
def comptoir(c):
    def col(i, r): return "".join(f"M{i * 10 + 5 - r} {130 + j * 11}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0" for j in range(15))
    old = f'<path fill="none" stroke="{c["line"]}" stroke-width="1.4" d="{"".join(col(i, 3.6) for i in range(100))}"/>'
    new = "".join(f'<path class="c" style="animation-delay:{i * .035:.3f}s" d="{col(i, 3.6)}"/>' for i in range(100))
    return (text("Comptoir", 0, 52, 58, c["fg"], HEAVY) + text("Chaque commande est calculée par l’ancien code et par le nouveau.", 0, 98, 25, c["mute"])
            + text("même résultat", 1000, 52, 40, c["ok"], HEAVY, "end") + old + f'<g fill="{c["ok"]}">{new}</g>')


save("comptoir", 1000, 296, lambda c: """
.c{animation:drop 10s infinite backwards}
@keyframes drop{0%{transform:translateY(-26px);opacity:0;animation-timing-function:cubic-bezier(.2,.9,.3,1)}7%,88%{transform:none;opacity:1}92%,to{transform:none;opacity:0}}""", comptoir)


# --- ClaimFlow: the four-eyes rule, with four eyes ---------------------------------------------------------------
def claim(c):
    def eyes(who, x, look):
        return "".join(
            f'<g class="lid {who}"><ellipse cx="{x + k * 88}" cy="172" rx="38" ry="31" fill="{c["eye"]}" stroke="{c["fg"]}" stroke-width="4"/><circle class="pu {who}p" cx="{x + k * 88 + look}" cy="174" r="15" fill="{c["pupil"]}"/></g>' for k in (0, 1))
    def seal(cls, x):
        return (f'<circle class="slot {cls}s" cx="{x}" cy="212" r="19" fill="none" stroke="{c["mute"]}" stroke-width="3" stroke-dasharray="5 4"/>'
                f'<g class="{cls}"><circle cx="{x}" cy="212" r="21" fill="{c["yes"]}"/><path d="M{x - 9} 212l6 7 12-13" fill="none" stroke="{c["onyes"]}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return (text("ClaimFlow", 0, 52, 58, c["fg"], HEAVY) + text("Personne ne paie seul.", 1000, 48, 25, c["mute"], MED, "end")
            + eyes("a", 96, 14) + eyes("b", 816, -14)
            + text("approuve", 140, 248, 25, c["mute"], MED, "middle") + text("verse l’argent", 860, 248, 25, c["mute"], MED, "middle")
            + f'<g class="card"><rect class="paper" x="344" y="92" width="312" height="160" rx="22" fill="none" stroke="{c["yes"]}" stroke-width="4"/>'
            + text("25 000 €", 500, 164, 58, c["fg"], HEAVY, "middle") + seal("s1", 466) + seal("s2", 534) + "</g>")


save("claimflow", 1000, 270, lambda c: f"""
.lid,.s1,.s2{{transform-box:fill-box;transform-origin:center}}
.lid,.pu,.s1,.s2,.s2s,.card,.paper{{animation:9s infinite}}
.a{{animation-name:a}}@keyframes a{{0%,4%{{transform:scaleY(.07)}}8%,28%{{transform:none}}29.5%{{transform:scaleY(.07)}}31%,93%{{transform:none}}97%,to{{transform:scaleY(.07)}}}}
.b{{animation-name:b}}@keyframes b{{0%,52%{{transform:scaleY(.07)}}56%,76%{{transform:none}}77.5%{{transform:scaleY(.07)}}79%,93%{{transform:none}}97%,to{{transform:scaleY(.07)}}}}
.s1{{animation-name:s1}}@keyframes s1{{0%,18%{{transform:scale(0)}}21%{{transform:scale(1.3)}}23%,93%{{transform:none}}96%,to{{transform:scale(0)}}}}
.s2{{animation-name:s2}}@keyframes s2{{0%,66%{{transform:scale(0)}}69%{{transform:scale(1.3)}}71%,93%{{transform:none}}96%,to{{transform:scale(0)}}}}
.s2s{{animation-name:no}}@keyframes no{{36%{{stroke:{c['mute']}}}37%,47%{{stroke:{c['no']}}}49%{{stroke:{c['mute']}}}}}
.card{{animation-name:sh}}@keyframes sh{{37%{{transform:none}}38.5%{{transform:translateX(-11px)}}40%{{transform:translateX(10px)}}41.5%{{transform:translateX(-7px)}}43%{{transform:translateX(5px)}}44.5%{{transform:none}}}}
.paper{{animation-name:pa}}@keyframes pa{{0%,36%{{stroke:{c['line']}}}37%,45%{{stroke:{c['no']}}}48%,68%{{stroke:{c['line']}}}71%,93%{{stroke:{c['yes']}}}96%,to{{stroke:{c['line']}}}}}""", claim)


# --- Links -------------------------------------------------------------------------------------------------------
for name, label in (("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("email", "M’écrire")):
    d, w = outline(label, 19, BOLD); w = round(w + 44); main = name == "portfolio"
    save(f"link-{name}", w, 44, lambda c: "", lambda c: (
        f'<rect x="1.5" y="1.5" width="{w - 3}" height="41" rx="20.5" fill="{c["ok"] if main else "none"}" stroke="{c["ok"] if main else c["mute"]}" stroke-width="2"/>'
        f'<path transform="translate(22 28.5)" fill="{c["on"] if main else c["fg"]}" d="{d}"/>'))
