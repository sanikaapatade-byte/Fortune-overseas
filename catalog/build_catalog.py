"""Build the Fortune Overseas product catalogue (HTML -> PDF via headless Chrome)."""
import html, os, re, subprocess, sys, urllib.parse
from pathlib import Path
from PIL import Image

ROOT = Path(sys.argv[1])            # repo root
OUT_PDF = Path(sys.argv[2])
WORK = Path(__file__).parent / "catalog_build"
IMG_DIR = WORK / "img"
IMG_DIR.mkdir(parents=True, exist_ok=True)

HERE = Path(__file__).parent
# Product list: optional 3rd argument (e.g. catalog/products_31.ts), otherwise the website's catalog.ts
DATA = Path(sys.argv[3]) if len(sys.argv) > 3 else ROOT / "src/data/catalog.ts"
# Catalog-only image replacements, keyed by product id (files live next to this script)
IMAGE_OVERRIDES = {"usb-extender": ROOT / "src/assets/images/hardware/rj45.jpeg"}

src = DATA.read_text(encoding="utf-8")
block = src[src.index("export const PRODUCTS"):src.index("export function buildWhatsAppUrl")]

def field(obj, name):
    m = re.search(rf"{name}:\s*'((?:[^'\\]|\\.)*)'", obj)
    return m.group(1).replace("\\'", "'") if m else ""

products = []
for obj in re.findall(r"\{[^{}]*?id:[^{}]*?\}", block, re.S):
    products.append({k: field(obj, k) for k in
                     ["id", "name", "category", "hsCode", "origin", "moq", "packaging", "description", "image"]})

def prep_image(web_path, key, max_px=900, keep_alpha=False):
    p = IMAGE_OVERRIDES.get(key) or ROOT / urllib.parse.unquote(web_path).lstrip("/")
    im = Image.open(p)
    im.thumbnail((max_px, max_px))
    if keep_alpha:
        out = IMG_DIR / f"{key}.png"; im.save(out)
    else:
        out = IMG_DIR / f"{key}.jpg"; im.convert("RGB").save(out, quality=85)
    return out.as_uri()

def product_image(web_path, key, max_px=900):
    """Give every product photo the same look: trim the plain background around the
    product, then centre it on a white canvas with an even margin so nothing touches
    the edge of the card (no product looks cut off)."""
    from PIL import ImageChops
    p = IMAGE_OVERRIDES.get(key) or ROOT / urllib.parse.unquote(web_path).lstrip("/")
    im = Image.open(p).convert("RGB")
    w, h = im.size
    corners = [im.getpixel(xy) for xy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]]
    light_bg = all(min(c) > 225 for c in corners)
    if light_bg:  # cut-out product on white: trim the empty border
        diff = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).convert("L")
        box = diff.point(lambda v: 255 if v > 22 else 0).getbbox()
        if box:
            im = im.crop(box)
    pad = int(max(im.size) * (0.06 if light_bg else 0.03))
    canvas = Image.new("RGB", (im.width + 2 * pad, im.height + 2 * pad), (255, 255, 255))
    canvas.paste(im, (pad, pad))
    canvas.thumbnail((max_px, max_px))
    out = IMG_DIR / f"{key}.jpg"
    canvas.save(out, quality=88)
    return out.as_uri()

for pr in products:
    pr["img"] = product_image(pr["image"], pr["id"])

logo = prep_image("/src/assets/images/logo/fortunelogo.png", "logo", 700, keep_alpha=True)
cover_bg = prep_image("/src/assets/images/aerial-view-cargo-ship-cargo-container-harbor.jpg", "cover", 1800)
about_img = prep_image("/src/assets/images/about_trade_logistics_1795018662167.jpg", "about", 1200)
back_bg = prep_image("/src/assets/images/international-container-cargo-ship-harborfreight-transportation-shipping-ai-generative.jpg", "back", 1800)

CATS = [
    ("Security & Surveillance", "01", "Access control, CCTV and networking hardware for commercial, residential and industrial installations."),
    ("Vitamin & Pharma", "02", "Pharmaceutical-grade vitamins for nutraceutical, supplement, cosmetic and animal-nutrition manufacturers."),
    ("Food Additive", "03", "Food-grade acidulants, flavour enhancers and stabilisers for food processing and beverage industries."),
    ("Industrial Grade", "04", "Industrial-grade polymers and chemicals for construction, resins, agriculture and manufacturing."),
]
COMPANY = dict(
    address="Thatwade, Pimpri-Chinchwad, Pune 411033, Maharashtra, India",
    phone="+91 72495 91154", wa="917249591154",
    email="info@fortuneoverseas.co.in",
    ports="Nhava Sheva (JNPT) & Mumbai Air Cargo",
    hours="Monday to Saturday, 09:30 AM to 06:30 PM IST",
)
e = html.escape
PER_PAGE = 6

page_no = [0]
def footer():
    page_no[0] += 1
    return f"""<div class="foot"><span>Fortune Overseas &middot; Product Catalogue 2026</span>
      <span>{e(COMPANY['email'])} &middot; WhatsApp {e(COMPANY['phone'])}</span><span class="pn">{page_no[0]:02d}</span></div>"""

def header(cat, num):
    return f"""<div class="head"><img src="{logo}" class="hlogo"><div class="hbrand">FORTUNE <b>OVERSEAS</b></div>
      <div class="hcat"><span>{num}</span>{e(cat)}</div></div>"""

def card(p):
    return f"""<div class="card"><div class="ph"><img src="{p['img']}"></div>
      <div class="cb"><h3>{e(p['name'])}</h3><p>{e(p['description'])}</p>
      <div class="specs"><div><i>HS Code</i>{e(p['hsCode'].replace('HS ',''))}</div><div><i>MOQ</i>{e(p['moq'])}</div>
      <div><i>Packing</i>{e(p['packaging'])}</div></div></div></div>"""

pages = []
# Cover (page 1, no footer)
page_no[0] += 1
pages.append(f"""<section class="page cover" style="background-image:url('{cover_bg}')">
  <div class="cv-shade"></div>
  <div class="cv-top"><img src="{logo}" class="cv-logo"><div><div class="cv-brand">FORTUNE <b>OVERSEAS</b></div>
    <div class="cv-sub">Domestic &amp; International Trade &middot; Pune, India</div></div></div>
  <div class="cv-mid"><div class="kick">Product Catalogue 2026</div>
    <h1>Security Surveillance<br>&amp; Chemical Trading</h1>
    <p>Domestic and global supply of security hardware, vitamins, food additives and industrial chemicals, backed by reliable sourcing, documentation and logistics.</p></div>
  <div class="cv-cats">{''.join(f'<div><span>{n}</span>{e(c)}</div>' for c,n,_ in CATS)}</div>
</section>""")

# About + contents
counts = {c: sum(p['category'] == c for p in products) for c, _, _ in CATS}
toc_page = 3
toc = []
for c, n, d in CATS:
    toc.append(f'<div class="toc-row"><span class="tn">{n}</span><div><b>{e(c)}</b><small>{e(d)}</small></div><span class="tc">{counts[c]} products &middot; p.{toc_page:02d}</span></div>')
    toc_page += -(-counts[c] // PER_PAGE)
pages.append(f"""<section class="page about">
  {header('About Us', '')}
  <div class="ab-grid">
    <div><div class="kick dark">Who we are</div><h2>A Pune-based trading company for security hardware and chemicals</h2>
      <p class="lead">Operating from Pune, Maharashtra, Fortune Overseas serves both domestic and international markets. We supply security and surveillance products and food, industrial and pharmaceutical grade chemicals to dealers across India, and manage import and export operations for global buyers.</p></div>
    <img src="{about_img}" class="ab-img">
  </div>
  <div class="metrics"><div><b>30+</b>Products in catalogue</div><div><b>4</b>Product categories</div><div><b>PAN India</b>Domestic supply</div><div><b>Global</b>Import &amp; export reach</div></div>
  <div class="pillars">
    <div><span>01</span><h4>Domestic Trading &amp; Supply</h4><p>Security &amp; surveillance, food, industrial and pharmaceutical grade chemicals supplied to dealers across India.</p></div>
    <div><span>02</span><h4>Import &amp; Export Operations</h4><p>End-to-end handling of documentation, customs clearance and logistics via Nhava Sheva (JNPT) and Mumbai Air Cargo.</p></div>
    <div><span>03</span><h4>Quality Assured Sourcing</h4><p>Hardware and pharma products sourced from certified manufacturers, compliant with international quality and safety standards.</p></div>
  </div>
  <h3 class="toc-h">Contents</h3><div class="toc">{''.join(toc)}</div>
  {footer()}
</section>""")

# Product pages
for c, n, d in CATS:
    items = [p for p in products if p['category'] == c]
    for i in range(0, len(items), PER_PAGE):
        chunk = items[i:i + PER_PAGE]
        intro = f'<div class="intro"><h2>{e(c)}</h2><p>{e(d)}</p></div>' if i == 0 else ''
        pages.append(f"""<section class="page prod">{header(c, n)}{intro}
          <div class="grid {'short' if intro else ''}">{''.join(card(p) for p in chunk)}</div>{footer()}</section>""")

# Back cover / contact
wa_link = f"https://wa.me/{COMPANY['wa']}?text=" + urllib.parse.quote("Hello Fortune Overseas, I would like a quotation for:")
pages.append(f"""<section class="page back" style="background-image:url('{back_bg}')"><div class="cv-shade"></div>
  <div class="bk-in"><img src="{logo}" class="bk-logo"><div class="cv-brand">FORTUNE <b>OVERSEAS</b></div>
  <div class="kick">Get in touch</div><h2>Trade enquiries &amp; product sourcing</h2>
  <p class="bk-lead">Reach our Pune trade desk for domestic orders, import and export quotes or bulk sourcing. Prices are quoted on request based on quantity and destination.</p>
  <div class="ct">
    <a href="{wa_link}"><i>WhatsApp &amp; Trade Desk</i><b>{e(COMPANY['phone'])}</b></a>
    <a href="mailto:{COMPANY['email']}"><i>Email</i><b>{e(COMPANY['email'])}</b></a>
    <div><i>Office</i><b>{e(COMPANY['address'])}</b></div>
    <div><i>Port access</i><b>{e(COMPANY['ports'])}</b></div>
    <div><i>Business hours</i><b>{e(COMPANY['hours'])}</b></div>
  </div></div>
  <div class="bk-foot">&copy; 2026 Fortune Overseas. Product images are for representation; specifications may vary by batch and supplier.</div>
</section>""")

CSS = (Path(__file__).parent / "catalog.css").read_text(encoding="utf-8")
doc = f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Fortune Overseas - Product Catalogue 2026</title><style>{CSS}</style></head><body>{''.join(pages)}</body></html>"
html_path = WORK / "catalog.html"
html_path.write_text(doc, encoding="utf-8")

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
subprocess.run([chrome, "--headless=new", "--disable-gpu", "--allow-file-access-from-files",
                "--no-pdf-header-footer", f"--print-to-pdf={OUT_PDF}", html_path.as_uri()], check=True)
print("products:", len(products), "pages:", len(pages), "->", OUT_PDF)
