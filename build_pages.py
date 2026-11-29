"""Builds dist/: home page, one SEO landing page per place, sitemap.xml, robots.txt, 404.html.
Edit PLACES to add more. Run by the GitHub Actions workflow; you can also run it locally:
    SITE_URL=https://you.github.io/window-seat python3 build_pages.py
"""
import os, re, shutil, datetime, html

SITE = os.environ.get("SITE_URL", "http://localhost:8000").rstrip("/")
PLACES = ["Kolkata","Darjeeling","Delhi","Mumbai","Jaipur","Goa","Varanasi","Kerala","Shimla","Leh Ladakh",
          "Kyoto","Tokyo","Bangkok","Singapore","Bali","Dubai","Istanbul","Paris","London","Rome",
          "Venice","Lisbon","Barcelona","Santorini","Amsterdam","New York","San Francisco","Cape Town","Sydney","Reykjavik"]

def slug(n): return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
def swap(t, a, b):
    assert a in t, a
    return t.replace(a, b)

src = open("index.html", encoding="utf-8").read()
popular = "".join(f'<a href="__SITE_URL__/place/{slug(p)}/">{html.escape(p)}</a>' for p in PLACES)
base = swap(src, "<!--POPULAR-->", popular)

shutil.rmtree("dist", ignore_errors=True)
os.makedirs("dist/place")
open("dist/.nojekyll", "w").close()
def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8").write(text.replace("__SITE_URL__", SITE))
if os.path.exists("og.png"): shutil.copy("og.png", "dist/og.png")

write("dist/index.html", base)

HOME_TITLE = "Window Seat – news, videos, map &amp; photos for any place"
HOME_DESC = "Search any city or landmark and see local news, YouTube videos, Instagram and Facebook reels, a map and photos in one place."
for p in PLACES:
    e = html.escape(p); s = slug(p); url = f"__SITE_URL__/place/{s}/"
    title = f"{e} – news, videos, map &amp; photos | Window Seat"
    desc = f"Latest news, YouTube videos, reels, map and photos from {e}. Everything around {e} in one view."
    t = base.replace(HOME_TITLE, title).replace(HOME_DESC, desc)
    t = swap(t, '<link rel="canonical" href="__SITE_URL__/">', f'<link rel="canonical" href="{url}">')
    t = swap(t, '<meta property="og:url" content="__SITE_URL__/">', f'<meta property="og:url" content="{url}">')
    t = swap(t, "See everything below you.", f"{e}: news, videos, map &amp; photos")
    t = swap(t, "<script>\n/* ---------- Settings", f'<script>window.PRESET={p!r};</script>\n<script>\n/* ---------- Settings')
    write(f"dist/place/{s}/index.html", t)

today = datetime.date.today().isoformat()
urls = [f"{SITE}/"] + [f"{SITE}/place/{slug(p)}/" for p in PLACES]
write("dist/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
write("dist/robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
write("dist/404.html", '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Page not found – Window Seat</title></head><body style="font-family:system-ui;text-align:center;padding:15vh 20px"><h1>This seat is empty</h1><p>We could not find that page.</p><p><a href="__SITE_URL__/">Search a place on Window Seat</a></p></body></html>')
print(f"Built {len(PLACES)} place pages for {SITE}")
