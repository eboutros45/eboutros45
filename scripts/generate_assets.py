#!/usr/bin/env python3
"""Generate the profile README's SVG assets in dark and light variants.

Run from the repository root:  python3 scripts/generate_assets.py
Every SVG under assets/ is rebuilt from the content defined below.
"""
import re
from pathlib import Path
from textwrap import wrap
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent / "assets"

SANS = "'Inter','SF Pro Display','Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"

THEMES = {
    "dark": dict(
        bg="#0B0D11", bg2="#12151B", surface="#13161D", border="#232833",
        hair="#1B1F27", text="#F2F0EC", muted="#8E95A2", faint="#5C6370",
        accent="#E3C285", accent2="#B8894A", chip="#181C24", glow="#E3C285",
        glow_op="0.16", grid_op="0.55",
    ),
    "light": dict(
        bg="#FBFAF7", bg2="#F3F0EA", surface="#FFFFFF", border="#E4DFD5",
        hair="#ECE8E0", text="#15171C", muted="#5E6470", faint="#9A9FA8",
        accent="#9C7433", accent2="#C9A465", chip="#F6F3EC", glow="#D9B77A",
        glow_op="0.22", grid_op="0.9",
    ),
}

MOTION_GUARD = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def svg(w, h, label, body, style=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}" fill="none">'
        f"<style>{style}{MOTION_GUARD}</style>{body}</svg>\n"
    )


def mono_width(s, size, spacing=0.0):
    return len(s) * (size * 0.6 + spacing)


def chips(items, x, y, t, size=13, pad=14, gap=8, h=30, max_x=None):
    out, cx = [], x
    for item in items:
        w = mono_width(item, size) + pad * 2
        if max_x and cx + w > max_x:
            cx, y = x, y + h + gap
        out.append(
            f'<rect x="{cx}" y="{y}" width="{w:.0f}" height="{h}" rx="{h/2}" '
            f'fill="{t["chip"]}" stroke="{t["border"]}"/>'
            f'<text x="{cx + pad}" y="{y + h/2 + size*0.36:.1f}" font-family="{MONO}" '
            f'font-size="{size}" fill="{t["muted"]}">{escape(item)}</text>'
        )
        cx += w + gap
    return "".join(out)


def defs_common(t, w, h, uid):
    return (
        f'<defs>'
        f'<radialGradient id="glow{uid}" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
        f'gradientTransform="translate({w*0.82} {h*0.1}) rotate(140) scale({w*0.55} {h*1.3})">'
        f'<stop stop-color="{t["glow"]}" stop-opacity="{t["glow_op"]}"/>'
        f'<stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="acc{uid}" x1="0" y1="0" x2="1" y2="0">'
        f'<stop stop-color="{t["accent"]}"/><stop offset="1" stop-color="{t["accent2"]}"/></linearGradient>'
        f'<linearGradient id="edge{uid}" x1="0" y1="0" x2="{w}" y2="{h}" gradientUnits="userSpaceOnUse">'
        f'<stop stop-color="{t["accent"]}" stop-opacity=".55"/>'
        f'<stop offset=".35" stop-color="{t["border"]}"/><stop offset="1" stop-color="{t["border"]}"/></linearGradient>'
        f'<radialGradient id="halo{uid}"><stop stop-color="{t["glow"]}" stop-opacity="{t["glow_op"]}"/><stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>'
        f'<pattern id="grid{uid}" width="32" height="32" patternUnits="userSpaceOnUse">'
        f'<path d="M32 0H0V32" stroke="{t["hair"]}" stroke-width="1"/></pattern>'
        f'<filter id="grain{uid}"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>'
        f'<feColorMatrix values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .05 0"/></filter>'
        f'</defs>'
    )


def frame(t, w, h, uid, r=20, grid=True):
    g = (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="url(#grid{uid})" '
         f'opacity="{t["grid_op"]}"/>') if grid else ""
    return (
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="{t["bg"]}"/>' + g +
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="url(#glow{uid})"/>'
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" filter="url(#grain{uid})"/>'
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" stroke="url(#edge{uid})"/>'
    )


# --------------------------------------------------------------------------- banner
def banner(t):
    w, h = 1200, 420
    style = (
        ".trace{stroke-dasharray:46 554;animation:run 5s linear infinite}"
        ".t1{animation-delay:-1.7s}.t2{animation-delay:-3.4s}"
        "@keyframes run{from{stroke-dashoffset:600}to{stroke-dashoffset:0}}"
        ".pulse{animation:pulse 2.4s ease-in-out infinite}"
        "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}"
    )
    # Chip motif on the right: a package with pins, traces routed out to ring nodes
    cx, cy, s = 960, 205, 128
    pins = []
    for i in range(6):
        o = -s / 2 + 16 + i * (s - 32) / 5
        pins.append(f"M{cx+o:.1f} {cy-s/2}v-14M{cx+o:.1f} {cy+s/2}v14M{cx-s/2} {cy+o:.1f}h-14M{cx+s/2} {cy+o:.1f}h14")
    p0 = lambda i: -s / 2 + 16 + i * (s - 32) / 5
    traces = [
        f"M{cx-s/2-14} {cy+p0(1):.1f}h-48l-24-24h-90",
        f"M{cx-s/2-14} {cy+p0(4):.1f}h-70l-30 30h-60",
        f"M{cx+p0(1):.1f} {cy-s/2-14}v-16l18-18h46",
        f"M{cx+s/2+14} {cy+p0(2):.1f}h60l30-30h50",
        f"M{cx+s/2+14} {cy+p0(5):.1f}h40l30 30h70",
        f"M{cx+p0(3):.1f} {cy+s/2+14}v34l-30 30h-80",
    ]
    def endpoint(tr):
        x, y, nums = 0.0, 0.0, re.findall(r"([MhvlH])(-?[\d.]+)(?:[ ]?(-?[\d.]+))?", tr)
        for cmd, a, b in nums:
            a = float(a); b = float(b) if b else 0.0
            if cmd == "M": x, y = a, b
            elif cmd == "h": x += a
            elif cmd == "v": y += a
            elif cmd == "l": x += a; y += b
        return x, y
    nodes = [endpoint(tr) for tr in traces]
    motif = (
        f'<circle cx="{cx}" cy="{cy}" r="190" fill="url(#halo0)"/>'
        f'<g stroke="{t["faint"]}" stroke-opacity=".55" stroke-width="1.5" stroke-linecap="round">'
        + "".join(f'<path d="{p}"/>' for p in pins) + "</g>"
        f'<g stroke="{t["faint"]}" stroke-opacity=".4" stroke-width="1.5" stroke-linejoin="round">'
        + "".join(f'<path d="{p}"/>' for p in traces) + "</g>"
        + "".join(
            f'<path class="trace t{i % 3}" d="{p}" stroke="{t["accent"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            for i, p in enumerate(traces))
        + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{t["bg"]}" stroke="{t["accent"]}" stroke-width="1.5"/>'
                  for x, y in nodes)
        + f'<rect x="{cx-s/2}" y="{cy-s/2}" width="{s}" height="{s}" rx="18" fill="{t["surface"]}" stroke="url(#edge0)" stroke-width="1.5"/>'
        f'<rect x="{cx-s/2+16}" y="{cy-s/2+16}" width="{s-32}" height="{s-32}" rx="10" stroke="{t["border"]}" stroke-dasharray="2 5"/>'
        f'<circle cx="{cx-s/2+14}" cy="{cy-s/2+14}" r="3" fill="{t["faint"]}"/>'
        f'<text x="{cx}" y="{cy+12}" text-anchor="middle" font-family="{SANS}" font-size="34" font-weight="600" '
        f'letter-spacing="-1" fill="url(#acc0)">EB</text>'
    )
    focus = "PRODUCT ENGINEERING   ·   SOFTWARE ARCHITECTURE   ·   AGENTIC SYSTEMS"
    body = (
        defs_common(t, w, h, 0) + frame(t, w, h, 0, r=24) + motif +
        f'<g font-family="{MONO}" font-size="14" letter-spacing="2.5">'
        f'<circle class="pulse" cx="70" cy="72" r="4.5" fill="{t["accent"]}"/>'
        f'<text x="86" y="77" fill="{t["accent"]}">ENGINEERING PORTFOLIO</text>'
        f'<text x="1130" y="77" text-anchor="end" fill="{t["faint"]}">BEIRUT, LB</text></g>'
        f'<g font-family="{SANS}">'
        f'<text x="64" y="196" font-size="88" font-weight="600" letter-spacing="-3.5" fill="{t["text"]}">Elie Boutros</text>'
        f'<text x="68" y="244" font-size="23" fill="{t["muted"]}">Computer Engineering · Lebanese American University</text>'
        f'<text x="68" y="290" font-size="20" fill="{t["text"]}">Building software products — '
        f'<tspan fill="{t["accent"]}">from concept to implementation.</tspan></text></g>'
        f'<path d="M64 344H1136" stroke="{t["border"]}"/>'
        f'<text x="68" y="378" font-family="{MONO}" font-size="13.5" letter-spacing="2" fill="{t["faint"]}">{focus}</text>'
        f'<text x="1132" y="378" text-anchor="end" font-family="{MONO}" font-size="12.5" letter-spacing="2" fill="{t["faint"]}">EB / 2026</text>'
    )
    return svg(w, h, "Elie Boutros — Computer Engineering, Lebanese American University", body, style)


# --------------------------------------------------------------------------- section headers
def section(t, num, title, kicker):
    w, h = 1200, 76
    body = (
        defs_common(t, w, h, 0) +
        f'<text x="2" y="46" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{t["accent"]}">{num}</text>'
        f'<text x="52" y="48" font-family="{SANS}" font-size="30" font-weight="600" letter-spacing="-.8" fill="{t["text"]}">{escape(title)}</text>'
        f'<text x="1198" y="46" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2.5" fill="{t["faint"]}">{escape(kicker)}</text>'
        f'<path d="M2 70H1198" stroke="{t["border"]}"/><path d="M2 70H120" stroke="url(#acc0)" stroke-width="2"/>'
    )
    return svg(w, h, f"{num} {title}", body)


# --------------------------------------------------------------------------- project cards
PROJECTS = [
    dict(slug="backroom", num="01", name="Backroom", status="PRIVATE",
         desc="A full-stack product focused on practical workflows and user experience.",
         tags=["full-stack", "product", "ux"]),
    dict(slug="fawaros", num="02", name="FawarOS", status="PRIVATE",
         desc="Software for restaurant operations and point-of-sale workflows.",
         tags=["point-of-sale", "operations"]),
    dict(slug="ibuddy", num="03", name="IBuddy", status="IN DEVELOPMENT",
         desc="An interactive study platform for IB Diploma students, with structured learning and practice.",
         tags=["edtech", "learning"]),
    dict(slug="ai-command-center", num="04", name="AI Command Center", status="PUBLIC",
         desc="Exploring the management of AI agents, skills and development workflows.",
         tags=["ai-agents", "skills", "workflows"]),
    dict(slug="lamma", num="05", name="LAMMA", status="PUBLIC",
         desc="A collaborative digital wallet and bill-splitting application.",
         tags=["spring-boot", "jdbc", "mysql"]),
    dict(slug="more", num="06", name="More work", status="ALL REPOS",
         desc="Experiments, academic projects and other software development work.",
         tags=["github.com/eboutros45 →"]),
]


def card(t, p, uid):
    w, h = 600, 300
    live = p["status"] in ("PUBLIC", "ALL REPOS")
    dev = p["status"] == "IN DEVELOPMENT"
    pill_txt = p["status"] + (" ↗" if live else "")
    pw = mono_width(pill_txt, 13, 1.5) + 36
    dot = t["accent"] if (live or dev) else t["faint"]
    pill = (
        f'<rect x="{w-40-pw:.0f}" y="34" width="{pw:.0f}" height="30" rx="15" fill="{t["chip"]}" stroke="{t["border"]}"/>'
        f'<circle class="{"pulse" if dev else ""}" cx="{w-40-pw+16:.0f}" cy="49" r="3.5" fill="{dot}"/>'
        f'<text x="{w-40-pw+26:.0f}" y="54" font-family="{MONO}" font-size="13" letter-spacing="1.5" fill="{t["muted"]}">{escape(pill_txt)}</text>'
    )
    lines = wrap(p["desc"], 48)
    desc = "".join(
        f'<text x="40" y="{172 + i*29}" font-family="{SANS}" font-size="19" fill="{t["muted"]}">{escape(l)}</text>'
        for i, l in enumerate(lines))
    body = (
        defs_common(t, w, h, uid) + frame(t, w, h, uid, r=18, grid=False) +
        f'<text x="{w-28}" y="{h-26}" text-anchor="end" font-family="{SANS}" font-size="150" font-weight="700" '
        f'letter-spacing="-8" fill="{t["text"]}" opacity=".035">{p["num"]}</text>'
        f'<text x="40" y="54" font-family="{MONO}" font-size="14" letter-spacing="2.5" fill="{t["accent"]}">PROJECT / {p["num"]}</text>'
        + pill +
        f'<text x="40" y="122" font-family="{SANS}" font-size="40" font-weight="600" letter-spacing="-1.4" fill="{t["text"]}">{escape(p["name"])}</text>'
        f'<path d="M40 140h44" stroke="url(#acc{uid})" stroke-width="2"/>'
        + desc + chips(p["tags"], 40, h - 74, t, size=14, h=32)
    )
    style = ".pulse{animation:pulse 2.4s ease-in-out infinite}@keyframes pulse{0%,100%{opacity:1}50%{opacity:.3}}"
    return svg(w, h, f'{p["name"]} — {p["desc"]}', body, style)


# --------------------------------------------------------------------------- toolkit
TOOLKIT = [
    ("LANGUAGES", ["C++", "Java", "TypeScript", "JavaScript", "SQL"]),
    ("FRONTEND", ["React", "Next.js", "Tailwind CSS", "HTML", "CSS"]),
    ("BACKEND & DATA", ["Spring Boot", "Node.js", "MySQL", "PostgreSQL", "Supabase"]),
    ("TOOLS & INFRA", ["Git", "GitHub", "Docker", "Postman", "Cloudflare"]),
    ("EMBEDDED", ["ESP32", "Arduino"]),
]


def toolkit(t):
    w, row = 1200, 64
    h = 48 + row * len(TOOLKIT) + 24
    rows = []
    for i, (label, items) in enumerate(TOOLKIT):
        y = 48 + i * row
        rows.append(
            f'<text x="48" y="{y+20}" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{t["faint"]}">{escape(label)}</text>'
            + chips(items, 300, y - 2, t, size=15, pad=18, gap=10, h=36)
            + (f'<path d="M48 {y+row-8}H1152" stroke="{t["hair"]}"/>' if i < len(TOOLKIT) - 1 else "")
        )
    body = defs_common(t, w, h, 0) + frame(t, w, h, 0, r=20, grid=False) + "".join(rows)
    label = "Technical toolkit — " + "; ".join(f"{l.title()}: {', '.join(i)}" for l, i in TOOLKIT)
    return svg(w, h, label, body)


# --------------------------------------------------------------------------- focus areas
FOCUS = [
    ("Product engineering", "Connecting user needs, product decisions", "and implementation."),
    ("Software architecture", "Maintainable systems, data integrity", "and clear business logic."),
    ("Agentic systems", "Structured AI-assisted development", "and orchestration."),
    ("Embedded systems", "Connecting software with", "physical devices."),
]


def focus(t):
    w, gap, ch = 1200, 20, 176
    cw = (w - gap) / 2
    h = ch * 2 + gap
    cells = []
    for i, (title, a, b) in enumerate(FOCUS):
        x, y = (i % 2) * (cw + gap), (i // 2) * (ch + gap)
        cells.append(
            f'<rect x="{x+1:.1f}" y="{y+1}" width="{cw-2:.1f}" height="{ch-2}" rx="18" fill="{t["bg"]}" stroke="url(#edge0)"/>'
            f'<text x="{x+36:.1f}" y="{y+62}" font-family="{MONO}" font-size="15" letter-spacing="2" fill="{t["accent"]}">0{i+1}</text>'
            f'<text x="{x+92:.1f}" y="{y+64}" font-family="{SANS}" font-size="27" font-weight="600" letter-spacing="-.7" fill="{t["text"]}">{title}</text>'
            f'<path d="M{x+92:.1f} {y+82}h36" stroke="url(#acc0)" stroke-width="2"/>'
            f'<text x="{x+92:.1f}" y="{y+116}" font-family="{SANS}" font-size="19" fill="{t["muted"]}">{a}</text>'
            f'<text x="{x+92:.1f}" y="{y+142}" font-family="{SANS}" font-size="19" fill="{t["muted"]}">{b}</text>'
        )
    label = "Engineering interests — " + "; ".join(f"{a}: {b} {c}" for a, b, c in FOCUS)
    return svg(w, h, label, defs_common(t, cw, ch, 0) + "".join(cells))


# --------------------------------------------------------------------------- footer
def footer(t):
    w, h = 1200, 80
    body = (
        defs_common(t, w, h, 0) +
        f'<path d="M2 20H1198" stroke="{t["border"]}"/>'
        f'<text x="2" y="58" font-family="{MONO}" font-size="12.5" letter-spacing="2.5" fill="{t["faint"]}">ELIE BOUTROS  /  COMPUTER ENGINEERING  /  LEBANON</text>'
        f'<text x="1198" y="58" text-anchor="end" font-family="{SANS}" font-size="22" font-weight="600" letter-spacing="-1" fill="url(#acc0)">EB</text>'
    )
    return svg(w, h, "Elie Boutros / Computer Engineering / Lebanon", body)


SECTIONS = [
    ("about", "01", "About", "WHO I AM"),
    ("work", "02", "Selected work", "2024 — PRESENT"),
    ("toolkit", "03", "Technical toolkit", "STACK"),
    ("focus", "04", "Engineering interests", "WHAT DRIVES ME"),
    ("links", "05", "Elsewhere", "LINKS"),
]


def main():
    for old in ROOT.rglob("*.svg"):
        old.unlink()
    for name, t in THEMES.items():
        out = {
            f"banner-{name}.svg": banner(t),
            f"toolkit-{name}.svg": toolkit(t),
            f"focus-{name}.svg": focus(t),
            f"footer-{name}.svg": footer(t),
        }
        for slug, num, title, kicker in SECTIONS:
            out[f"sections/{slug}-{name}.svg"] = section(t, num, title, kicker)
        for i, p in enumerate(PROJECTS):
            out[f"projects/{p['slug']}-{name}.svg"] = card(t, p, i + 1)
        for rel, content in out.items():
            path = ROOT / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    print(f"wrote {len(list(ROOT.rglob('*.svg')))} files")


if __name__ == "__main__":
    main()
