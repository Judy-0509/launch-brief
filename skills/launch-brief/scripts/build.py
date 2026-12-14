"""Launch Brief builder.

Run from your work folder:
    python3 <skill>/scripts/build.py data/<slug>.json [--placeholder]

Work folder layout: data/<slug>.json, img/<slug>/*.webp|png|jpg, out/ (created).
"""
import argparse, base64, json, pathlib, re, subprocess, sys
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup, escape

SKILL = pathlib.Path(__file__).resolve().parent.parent
FONT = SKILL / "assets/fonts/PretendardVariable.woff2"
WORK = pathlib.Path.cwd()
PLACEHOLDER = False


def is_thumb(name):
    return name.startswith("t_")


def img_size(img_dir, name):
    for ext in ("webp", "png", "jpg"):
        p = img_dir / f"{name}.{ext}"
        if p.exists():
            from PIL import Image
            return Image.open(p).size
    if PLACEHOLDER:
        return (160, 200) if is_thumb(name) else (800, 450)
    sys.exit(f"missing image: {img_dir / name}.(webp|png|jpg)")


def placeholder_uri(name):
    w, h = (160, 200) if is_thumb(name) else (800, 450)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e8eef7"/>'
           f'<stop offset="1" stop-color="#cfd8e6"/></linearGradient></defs><rect width="{w}" height="{h}" fill="url(#g)"/>'
           f'<text x="50%" y="50%" fill="#6e7d93" font-family="sans-serif" font-size="{14 if is_thumb(name) else 26}" '
           f'text-anchor="middle" dominant-baseline="middle">{name}</text></svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def rich(s):
    return re.sub(r"\*\*(.+?)\*\*", r'<tspan class="pf-k">\1</tspan>', str(escape(s)))


def callout_svg(b, img_dir):
    W, H = b["view"]
    ix, iy, iw, ih = b["at"]
    nat = img_size(img_dir, b["image"])
    cx, cy, cw, ch = b.get("crop", [0, 0, *nat])
    k = iw / cw
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(b.get("title", ""))}">',
           f'<rect class="pf-bg" width="{W}" height="{H}"/>',
           f'<svg x="{ix}" y="{iy}" width="{iw}" height="{ih}" viewBox="{cx} {cy} {cw} {ch}" preserveAspectRatio="xMidYMid slice">'
           f'<image href="__IMG_{b["image"]}__" width="{nat[0]}" height="{nat[1]}" preserveAspectRatio="none"/></svg>']
    for p in b["points"]:
        ax, ay = round(ix + (p["a"][0] - cx) * k), round(iy + (p["a"][1] - cy) * k)
        ty = p.get("ty", ay)
        tx = p["tx"]
        end = tx + 14 if p["side"] == "left" else tx - 14
        path = f"M{ax},{ay} L{ax},{ty} L{end},{ty}" if ty != ay else f"M{ax},{ay} L{end},{ty}"
        out.append(f'<path class="pf-ln" d="{path}"/>')
        anchor = "end" if p["side"] == "left" else "start"
        out.append(f'<text class="pf-t" x="{tx}" y="{ty + 8}" text-anchor="{anchor}">{escape(p["title"])}</text>')
        for i, line in enumerate(p["lines"]):
            out.append(f'<text class="pf-b" x="{tx}" y="{ty + 40 + i * 27}" text-anchor="{anchor}">{rich(line)}</text>')
        out.append(f'<circle class="pb-ring" cx="{ax}" cy="{ay}" r="15"/><circle class="pb-dot" cx="{ax}" cy="{ay}" r="11.5"/>'
                   f'<text class="pb-n" x="{ax}" y="{ay + 5}">{p["n"]}</text>')
    out.append("</svg>")
    return Markup("".join(out))


def positioning_svg(b, img_dir):
    W, H, L, R, T, B = 920, 500, 70, 28, 112, 58
    X, Y = b["x"], b["y"]
    sx = lambda v: L + (v - X["min"]) / (X["max"] - X["min"]) * (W - L - R)
    sy = lambda v: (H - B) - (v - Y["min"]) / (Y["max"] - Y["min"]) * (H - B - T)
    xfmt = X.get("fmt", "${:,}")
    yunit = Y.get("unit", "g")
    o = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(b["title"])}">', '<g class="grid">']
    for v in range(X["min"], X["max"] + 1, X["step"]):
        o.append(f'<line x1="{sx(v):.1f}" y1="{T - 8}" x2="{sx(v):.1f}" y2="{H - B}"/>')
    for v in range(Y["min"], Y["max"] + 1, Y["step"]):
        o.append(f'<line x1="{L}" y1="{sy(v):.1f}" x2="{W - R}" y2="{sy(v):.1f}"/>')
    o.append("</g>")
    o.append(f'<line class="axis" x1="{L}" y1="{H - B}" x2="{W - R}" y2="{H - B}"/>')
    for v in range(X["min"], X["max"] + 1, X["step"]):
        o.append(f'<text x="{sx(v):.1f}" y="{H - B + 22}" text-anchor="middle">{escape(xfmt.format(v))}</text>')
    for v in range(Y["min"], Y["max"] + 1, Y["step"]):
        o.append(f'<text x="{L - 10}" y="{sy(v) + 4:.1f}" text-anchor="end">{v}{escape(yunit)}</text>')
    o.append(f'<text x="{W - R}" y="{H - 6}" text-anchor="end">{escape(X["label"])} →</text>')
    o.append(f'<text x="{L - 10}" y="{T - 22}" text-anchor="end">↑ {escape(Y["label"])}</text>')
    pts = b["points"]
    for p in pts:
        if p.get("ss"):
            o.append(f'<rect class="ssbg" x="{sx(p["x"]) - 74:.1f}" y="{sy(p["y"]) - 94:.1f}" width="148" height="140"/>')
    if b.get("link"):
        a, c = pts[b["link"]["from"]], pts[b["link"]["to"]]
        x1, y1, x2, y2 = sx(a["x"]), sy(a["y"]), sx(c["x"]), sy(c["y"])
        o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="var(--accent)" stroke-width="1.5" stroke-dasharray="4 4"/>')
        o.append(f'<text class="acc lbl2" x="{(x1 + x2) / 2 + 12:.1f}" y="{(y1 + y2) / 2 + 4:.1f}">{escape(b["link"]["label"])}</text>')
    for p in pts:
        cx, cy = sx(p["x"]), sy(p["y"])
        iw0, ih0 = img_size(img_dir, p["img"])
        h = 70
        w = iw0 * h / ih0
        o.append(f'<rect class="{"plate-ss" if p.get("ss") else "plate"}" x="{cx - w / 2 - 4:.1f}" y="{cy - 10 - h - 4:.1f}" width="{w + 8:.1f}" height="{h + 8}" rx="10"/>')
        o.append(f'<image href="__IMG_{p["img"]}__" x="{cx - w / 2:.1f}" y="{cy - 10 - h:.1f}" width="{w:.1f}" height="{h}"/>')
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{"var(--accent)" if p.get("ss") else "var(--ink)"}" stroke="var(--panel)" stroke-width="2"/>')
        o.append(f'<text class="lbl{" acc" if p.get("ss") else ""}" x="{cx:.1f}" y="{cy + 22:.1f}" text-anchor="middle">{escape(p["name"])}</text>')
        o.append(f'<circle class="hit" tabindex="0" cx="{cx:.1f}" cy="{cy - 36:.1f}" r="48" data-n="{escape(p["name"])}" data-d="{escape(p["d"])}"/>')
    o.append("</svg>")
    return Markup("".join(o))


def press_calc(b):
    flags = b["flags"]
    kr, en = b["articles"]["kr"], b["articles"]["en"]
    for a in kr + en:
        if len(a[1]) != len(flags):
            sys.exit(f"press: '{a[0]}' has {len(a[1])} flags, expected {len(flags)}")
    b["n_kr"], b["n_en"] = len(kr), len(en)
    n = len(kr) + len(en)
    for g in b["groups"]:
        for r in g["rows"]:
            i = flags.index(r["flag"])
            r["kr"] = sum(a[1][i] == "Y" for a in kr)
            r["en"] = sum(a[1][i] == "Y" for a in en)
            r["wk"] = round(r["kr"] / n * 100, 2)
            r["we"] = round(r["en"] / n * 100, 2)
        g["rows"].sort(key=lambda r: -(r["kr"] + r["en"]))


def contrast_warn(theme):
    def lum(h):
        h = h.lstrip("#")
        c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])
    ink = theme.get("hero_ink", "")
    stops = re.findall(r"#[0-9a-fA-F]{6}", theme.get("hero_bg", ""))
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", ink) or not stops:
        return
    worst = min((max(lum(ink), lum(s)) + .05) / (min(lum(ink), lum(s)) + .05) for s in stops)
    if worst < 4.5:
        print(f"warning: hero_ink {ink} contrast {worst:.2f}:1 against hero_bg (target 4.5:1)")


def required_images(node, acc):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("img", "image") and isinstance(v, str):
                acc.add(v)
            else:
                required_images(v, acc)
    elif isinstance(node, list):
        for v in node:
            required_images(v, acc)
    return acc


def subset_font(text, work):
    if not FONT.exists():
        sys.exit(f"font not found: {FONT}")
    chars = set(text) | {chr(c) for c in range(0x20, 0x7F)} | set("·→←↑▲▼×‘’“”…%~★—")
    (work / "chars.txt").write_text("".join(sorted(chars)), encoding="utf-8")
    sub = work / "sub.woff2"
    subprocess.run([sys.executable, "-m", "fontTools.subset", str(FONT), f"--text-file={work / 'chars.txt'}",
                    "--flavor=woff2", f"--output-file={sub}", "--layout-features=*", "--no-hinting"], check=True)
    return base64.b64encode(sub.read_bytes()).decode()


def build(data_path):
    data = json.loads(pathlib.Path(data_path).read_text(encoding="utf-8"))
    img_dir = WORK / data["img_dir"]
    missing = [n for n in sorted(required_images(data, set()))
               if not any((img_dir / f"{n}.{e}").exists() for e in ("webp", "png", "jpg"))]
    if missing and not PLACEHOLDER:
        sys.exit(f"missing images in {img_dir}: {', '.join(missing)}\n(use --placeholder to build a draft)")
    contrast_warn(data.get("theme", {}))
    for s in data["sections"]:
        for b in s["blocks"]:
            t = b.get("type")
            if t == "callout":
                b["svg"] = callout_svg(b, img_dir)
            elif t == "positioning":
                b["svg"] = positioning_svg(b, img_dir)
            elif t == "press":
                press_calc(b)
    env = Environment(loader=FileSystemLoader(SKILL / "assets"), autoescape=True)
    env.filters["img"] = lambda n: Markup(f"__IMG_{n}__")
    html = env.get_template("template.html").render(**data)
    tmp = WORK / "out" / ".work"
    tmp.mkdir(parents=True, exist_ok=True)
    visible = re.sub(r"<style>.*?</style>|<script>.*?</script>|__IMG_\w+__", "", html, flags=re.S)
    html = html.replace("__FONT__", subset_font(visible, tmp))

    def img(m):
        name = m.group(1)
        for ext, mime in (("webp", "image/webp"), ("png", "image/png"), ("jpg", "image/jpeg")):
            p = img_dir / f"{name}.{ext}"
            if p.exists():
                return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()
        return placeholder_uri(name)

    html = re.sub(r"__IMG_(\w+)__", img, html)
    outs = [WORK / "out" / f'{data["slug"]}.html']
    if data["meta"].get("file_name"):
        outs.append(WORK / "out" / f'{data["meta"]["file_name"]}.html')
    for o in outs:
        o.write_text(html, encoding="utf-8")
        print(o, f"{len(html) / 1024:.0f}KB")
    if missing:
        print("placeholder images:", ", ".join(missing))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--placeholder", action="store_true", help="fill missing images with labeled placeholders")
    a = ap.parse_args()
    PLACEHOLDER = a.placeholder
    build(a.data)
