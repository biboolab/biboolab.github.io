"""
Biboo Lab - Digital Profile Page builder.

Reads every clients/*.json file and builds the website into docs/.
    python build.py

- clients/_biboolab.json  -> docs/            (Biboo Lab's own page, the site root)
- clients/<slug>.json     -> docs/<slug>/     (one client page)
- files starting with "_" (other than _biboolab.json) are ignored, e.g. _example.json

docs/ is deleted and rebuilt from scratch every time. Never edit it by hand.
Needs: pip install qrcode pillow opencv-python   (opencv is only used to verify QR codes)
"""

import html
import json
import re
import shutil
import sys
import urllib.parse
from pathlib import Path

import qrcode
import qrcode.image.svg
from PIL import Image

# The public address of the site. Change this ONE line when you move to your own
# domain (e.g. "https://biboolab.my/"), then rebuild. Used only for QR codes and
# share-preview tags; all links inside the pages are relative.
SITE_URL = "https://biboolab.github.io/"

ROOT = Path(__file__).resolve().parent
CLIENTS = ROOT / "clients"
CLIENT_ASSETS = ROOT / "client-assets"
LOGO_DIR = ROOT / "logo"
TEMPLATE = ROOT / "template" / "profile.html"
DOCS = ROOT / "docs"

BIBOO_LOGO_FILES = [
    "biboolab-logo-dark.svg",
    "biboolab-logo-light.svg",
    "biboolab-logo-mono-black.svg",
    "biboolab-icon.svg",
    "biboolab-icon-512.png",
]

DEFAULT_COLORS = {"primary": "#1E1B18", "accent": "#E8A33D", "background": "#FBF8F3", "text": "#1E1B18"}

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")

# ---------------------------------------------------------------- icons (24x24)
_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>'
ICONS = {
    "whatsapp": '<path d="M3.5 20.5l1.3-4.3A8.6 8.6 0 1 1 8 19.3z"/><path d="M9.2 8.3c.2 2.9 2.6 5.4 5.5 6l1.2-1.4-1.9-1.1-1 .8a5 5 0 0 1-2.4-2.4l.8-1-1.1-1.9z" stroke-width="1.5"/>',
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.3" cy="6.7" r=".6" fill="currentColor"/>',
    "tiktok": '<path d="M14 3v11.6a3.6 3.6 0 1 1-3.6-3.6"/><path d="M14 3c.5 2.7 2.4 4.5 5 4.7"/>',
    "facebook": '<path d="M14.5 21v-8h2.8l.5-3.4h-3.3V7.7c0-1 .4-1.7 1.8-1.7h1.6V3.1a20 20 0 0 0-2.4-.1c-2.5 0-4.2 1.5-4.2 4.3v2.3H8.5V13h2.8v8"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10.5V17M8 7.5v.01M12 17v-6.5M12 13.3c0-1.7 1.1-2.8 2.5-2.8s2.5.9 2.5 2.8V17"/>',
    "github": '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
    "google_maps": '<path d="M12 21s-7-6.1-7-11.5a7 7 0 0 1 14 0C19 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "shopee": '<path d="M4.5 8h15l-1.3 12.1a1 1 0 0 1-1 .9H6.8a1 1 0 0 1-1-.9z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/>',
    "website": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a14 14 0 0 1 0 18a14 14 0 0 1 0-18z"/>',
    "phone": '<path d="M21 16.5v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 1.1 3.8 2 2 0 0 1 3.1 1.6h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L7.1 9.5a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z" transform="translate(1 1) scale(.92)"/>',
    "email": '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/>',
    "extra": '<path d="M12 3l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.4 6.7 19.4l1.2-6L3.4 9.3l6-.7z"/>',
    "save": '<circle cx="9" cy="8" r="4"/><path d="M2 21v-1a6 6 0 0 1 6-6h2a6 6 0 0 1 4 1.5"/><path d="M19 14v7M15.5 17.5h7"/>',
}

# Button order and labels. Only links that exist in the JSON are shown.
BUTTONS = [
    ("whatsapp", "WhatsApp"),
    ("instagram", "Instagram"),
    ("tiktok", "TikTok"),
    ("facebook", "Facebook"),
    ("linkedin", "LinkedIn"),
    ("github", "GitHub"),
    ("google_maps", "Google Maps"),
    ("shopee", "Shopee"),
    ("website", "Website"),
    ("phone", "Call us"),
    ("email", "Email us"),
]
KNOWN_LINK_KEYS = {k for k, _ in BUTTONS} | {"whatsapp_message", "extra"}


# ---------------------------------------------------------------- helpers
def fail(msg):
    print(f"\nERROR: {msg}\n", file=sys.stderr)
    sys.exit(1)


def load_json(path):
    """JSON with whole-line // comments allowed."""
    text = path.read_text(encoding="utf-8-sig")
    text = "\n".join("" if line.lstrip().startswith("//") else line for line in text.splitlines())
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        fail(f"{path.name} is not valid JSON (line {e.lineno}, column {e.colno}): {e.msg}.\n"
             f"       Common causes: a missing comma, an extra comma after the last item, or missing quotes.")


def my_number(raw, field, fname):
    """Malaysian number -> international digits: '014-302 1032' -> '60143021032'."""
    digits = re.sub(r"\D", "", str(raw))
    if digits.startswith("0"):
        digits = "60" + digits[1:]
    if not (8 <= len(digits) <= 15):
        fail(f"{fname}: '{field}' number '{raw}' does not look like a phone number.")
    return digits


def hex_to_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def luminance(h):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in hex_to_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def readable_on(bg):
    """Pick near-white or near-black text, whichever reads better on bg."""
    return "#FFFFFF" if contrast(bg, "#FFFFFF") >= contrast(bg, "#1E1B18") else "#1E1B18"


def mix(a, b, t):
    ra, rb = hex_to_rgb(a), hex_to_rgb(b)
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(ra, rb))


def esc(s):
    return html.escape(str(s), quote=True)


def vcard_escape(s):
    return str(s).replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")


def image_size(path):
    """(width, height) of an svg/png/jpg/webp, for aspect ratio."""
    if path.suffix.lower() == ".svg":
        txt = path.read_text(encoding="utf-8", errors="ignore")[:3000]
        m = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', txt)
        if m:
            return float(m.group(1)), float(m.group(2))
        w = re.search(r'\bwidth="([\d.]+)', txt)
        h = re.search(r'\bheight="([\d.]+)', txt)
        return (float(w.group(1)), float(h.group(1))) if w and h else (1.0, 1.0)
    with Image.open(path) as im:
        return im.size


def fit(w, h, max_w, max_h):
    s = min(max_w / w, max_h / h)
    return round(w * s), round(h * s)


# ---------------------------------------------------------------- page parts
def build_links(data, fname):
    links = data.get("links", {}) or {}
    unknown = set(links) - KNOWN_LINK_KEYS
    if unknown:
        fail(f"{fname}: unknown link name(s) {sorted(unknown)}. Allowed: {sorted(KNOWN_LINK_KEYS)}")
    out = []  # (key, label, href, external?)
    for key, label in BUTTONS:
        val = str(links.get(key, "") or "").strip()
        if not val:
            continue
        if key == "whatsapp":
            href = "https://wa.me/" + my_number(val, key, fname)
            msg = str(links.get("whatsapp_message", "") or "").strip()
            if msg:
                href += "?text=" + urllib.parse.quote(msg, safe="")
            ext = True
        elif key == "phone":
            href = "tel:+" + my_number(val, key, fname)
            ext = False
        elif key == "email":
            if "@" not in val:
                fail(f"{fname}: email '{val}' is missing an @.")
            href = "mailto:" + val
            ext = False
        else:
            if not val.startswith(("https://", "http://")):
                fail(f"{fname}: '{key}' must be a full link starting with https:// (got '{val}').")
            href = val
            ext = True
        out.append((key, label, href, ext))
    # Extra buttons: "extra": [{"label": "...", "url": "..."}], shown after the standard ones.
    # url can be a full https:// link, or a page on this site such as "demo-cafe/".
    extras = links.get("extra") or []
    if not isinstance(extras, list):
        fail(f"{fname}: 'extra' must be a list like [{{\"label\": \"...\", \"url\": \"...\"}}].")
    for item in extras:
        label = str((item or {}).get("label", "")).strip()
        url = str((item or {}).get("url", "")).strip()
        if not label or not url:
            fail(f"{fname}: every 'extra' button needs a 'label' and a 'url'.")
        if url.startswith(("https://", "http://")):
            out.append(("extra", label, url, True))
        elif re.match(r"^[a-z0-9-]+/$", url):
            if not (CLIENTS / f"{url[:-1]}.json").exists():
                fail(f"{fname}: extra button '{label}' points to '{url}', but clients/{url[:-1]}.json does not exist.")
            out.append(("extra", label, url, False))
        else:
            fail(f"{fname}: extra button url '{url}' must start with https:// or be a client page like 'demo-cafe/'.")
    return out


def make_vcard(data, links):
    name = data["name"]
    raw = data.get("links", {}) or {}
    lines = ["BEGIN:VCARD", "VERSION:3.0", f"FN:{vcard_escape(name)}", f"N:;{vcard_escape(name)};;;",
             f"ORG:{vcard_escape(name)}"]
    if data.get("tagline"):
        lines.append(f"TITLE:{vcard_escape(data['tagline'])}")
    if raw.get("whatsapp"):
        lines.append(f"TEL;TYPE=CELL:+{my_number(raw['whatsapp'], 'whatsapp', '')}")
    if raw.get("phone"):
        lines.append(f"TEL;TYPE=WORK,VOICE:+{my_number(raw['phone'], 'phone', '')}")
    if raw.get("email"):
        lines.append(f"EMAIL;TYPE=INTERNET:{vcard_escape(raw['email'])}")
    lines.append(f"URL:{data['_page_url']}")
    for key, label, href, ext in links:
        if ext and key != "extra":
            lines.append(f"URL;TYPE={label.upper().replace(' ', '-')}:{href}")
    note = data.get("intro") or data.get("tagline")
    if note:
        lines.append(f"NOTE:{vcard_escape(note)}")
    lines.append("END:VCARD")
    return "\r\n".join(lines) + "\r\n"


def make_qr(url, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4, box_size=20)
    qr.add_data(url)
    qr.make(fit=True)
    # PNG: black modules on a transparent background (no white rectangle).
    img = qr.make_image(fill_color="black", back_color="transparent").convert("RGBA")
    img.save(out_dir / "qr.png")
    # SVG: one black path, no background rectangle, scalable for print.
    svg = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage)
    svg_bytes = svg.to_string(encoding="unicode")
    if "<rect" in svg_bytes:
        fail("QR SVG unexpectedly contains a background rectangle.")
    (out_dir / "qr.svg").write_text(svg_bytes, encoding="utf-8")
    verify_qr(out_dir / "qr.png", url)


def verify_qr(png, url):
    try:
        import cv2
        import numpy as np
    except ImportError:
        print("   ! opencv not installed - QR not verified (pip install opencv-python)")
        return
    rgba = Image.open(png).convert("RGBA")
    white = Image.new("RGBA", rgba.size, "white")
    white.alpha_composite(rgba)
    arr = np.array(white.convert("L"))
    decoded, _, _ = cv2.QRCodeDetector().detectAndDecode(arr)
    if decoded != url:
        fail(f"QR code {png} decodes to '{decoded}', expected '{url}'.")


def find_client_logo(slug):
    folder = CLIENT_ASSETS / slug
    found = {}
    for ext in (".svg", ".png", ".jpg", ".jpeg", ".webp"):
        p = folder / f"logo{ext}"
        if p.exists():
            found[ext] = p
    display = found.get(".svg") or found.get(".png") or found.get(".jpg") or found.get(".jpeg") or found.get(".webp")
    share = found.get(".png") or found.get(".jpg") or found.get(".jpeg")  # social apps can't show SVG/WebP
    return display, share


# ---------------------------------------------------------------- page build
def build_page(fname, data, slug, template):
    """slug=None -> root page (Biboo Lab)."""
    if not str(data.get("name", "")).strip():
        fail(f"{fname}: 'name' is required.")
    is_root = slug is None
    out_dir = DOCS if is_root else DOCS / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    assets = "assets/" if is_root else "../assets/"
    page_url = SITE_URL if is_root else f"{SITE_URL}{slug}/"
    data["_page_url"] = page_url

    colors = dict(DEFAULT_COLORS)
    for k, v in (data.get("colors") or {}).items():
        if k not in DEFAULT_COLORS:
            fail(f"{fname}: unknown colour '{k}'. Allowed: {list(DEFAULT_COLORS)}")
        if not HEX_RE.match(str(v)):
            fail(f"{fname}: colour '{k}' must look like #1E1B18 (got '{v}').")
        colors[k] = v.upper()

    # --- logo
    if is_root:
        logo_src_path = LOGO_DIR / "biboolab-logo-dark.svg"
        logo_rel = assets + "biboolab-logo-dark.svg"
        share_rel = "assets/biboolab-icon-512.png"
    else:
        display, share = find_client_logo(slug)
        logo_src_path = display
        logo_rel = None
        share_rel = "assets/biboolab-icon-512.png"
        if display:
            shutil.copy2(display, out_dir / display.name)
            logo_rel = display.name
        if share:
            if share != display:
                shutil.copy2(share, out_dir / share.name)
            share_rel = f"{slug}/{share.name}"

    name, tagline, intro = data["name"], data.get("tagline", ""), data.get("intro", "")
    parts = []
    if logo_src_path:
        w, h = image_size(logo_src_path)
        wide = w / h > 1.3
        dw, dh = fit(w, h, *((230, 132) if wide else (200, 150)))
        parts.append(f'<img class="logo{" wide" if wide else ""}" src="{esc(logo_rel)}" width="{dw}" height="{dh}" alt="{esc(name)} logo">')
        if data.get("logo_includes_name"):
            parts.append(f'<h1 class="sr">{esc(name)}</h1>')
        else:
            parts.append(f"<h1>{esc(name)}</h1>")
    else:
        parts.append(f'<h1 class="big">{esc(name)}</h1>')
    if tagline:
        cls = "tagline sr" if data.get("logo_includes_tagline") and logo_src_path else "tagline"
        parts.append(f'<p class="{cls}">{esc(tagline)}</p>')
    if intro:
        parts.append(f'<p class="intro">{esc(intro)}</p>')
    parts.append('<div class="accent-bar"></div>')

    # --- buttons
    links = build_links(data, fname)
    btns = []
    for key, label, href, ext in links:
        target = ' target="_blank" rel="noopener noreferrer"' if ext else ""
        cls = ' class="extra"' if key == "extra" else ""
        btns.append(f'<a{cls} href="{esc(href)}"{target}>{_SVG.format(ICONS[key])}<span>{esc(label)}</span></a>')
    btns.append(f'<a class="save" href="contact.vcf" download="{esc(re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-") or "contact")}.vcf">'
                f'{_SVG.format(ICONS["save"])}<span>Save Contact</span></a>')

    footer = ""
    if not is_root:  # always shown on client pages
        footer = ('<footer><a href="../"><img src="../assets/biboolab-icon.svg" width="10" height="17" alt="">'
                  'Want a page like this?<b>Biboo Lab</b></a></footer>')

    title = f"{name} | {tagline}" if tagline else name
    description = intro or tagline or f"Connect with {name}"
    values = {
        "TITLE": esc(title), "DESCRIPTION": esc(description), "PAGE_URL": esc(page_url),
        "OG_IMAGE": esc(SITE_URL + share_rel), "ASSETS": assets,
        "APPLE_ICON": assets + "biboolab-icon-512.png" if is_root else (
            share_rel.split("/", 1)[1] if share_rel.startswith(slug + "/") else assets + "biboolab-icon-512.png"),
        "PRIMARY": colors["primary"], "ON_PRIMARY": readable_on(colors["primary"]),
        "ACCENT": colors["accent"], "ON_ACCENT": readable_on(colors["accent"]),
        "BG": colors["background"], "TEXT": colors["text"],
        "MUTED": mix(colors["text"], colors["background"], 0.38),
        "HEADER": "\n".join(parts), "BUTTONS": "\n".join(btns), "FOOTER": footer,
    }
    page = template
    for k, v in values.items():
        page = page.replace("{{" + k + "}}", v)
    leftover = re.findall(r"{{\w+}}", page)
    if leftover:
        fail(f"template has unfilled placeholders: {leftover}")
    (out_dir / "index.html").write_text(page, encoding="utf-8")
    (out_dir / "contact.vcf").write_bytes(make_vcard(data, links).encode("utf-8"))
    make_qr(page_url, out_dir / "qr")
    print(f"   ok  {page_url}   ({len(links)} buttons{', logo' if logo_src_path else ''})")


def main():
    template = TEMPLATE.read_text(encoding="utf-8")
    for f in BIBOO_LOGO_FILES:
        if not (LOGO_DIR / f).exists():
            fail(f"missing logo file logo/{f}")
    if not (CLIENTS / "_biboolab.json").exists():
        fail("missing clients/_biboolab.json")

    if DOCS.exists():
        shutil.rmtree(DOCS)
    (DOCS / "assets").mkdir(parents=True)
    for f in BIBOO_LOGO_FILES:
        shutil.copy2(LOGO_DIR / f, DOCS / "assets" / f)
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    print("Building Biboo Lab pages...")
    build_page("_biboolab.json", load_json(CLIENTS / "_biboolab.json"), None, template)
    count = 0
    for path in sorted(CLIENTS.glob("*.json")):
        if path.name.startswith("_"):
            continue
        slug = path.stem
        if not SLUG_RE.match(slug):
            fail(f"file name '{path.name}' is not allowed. Use only lowercase letters, numbers and dashes, "
                 f"e.g. 'kedai-kopi-ali.json'.")
        if slug == "assets":
            fail("'assets' is reserved; choose another client name.")
        build_page(path.name, load_json(path), slug, template)
        count += 1
    print(f"Done: 1 Biboo Lab page + {count} client page(s) in docs/")


if __name__ == "__main__":
    main()
