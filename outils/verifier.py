"""Contrôles avant chaque pull request : liens internes, pages orphelines, sitemap, hreflang, JSON-LD, .md.

Usage, depuis la racine du dépôt :   python outils/verifier.py
Code de sortie 1 si un problème est trouvé.
"""
import html
import json
import pathlib
import re
import sys
from urllib.parse import urlparse

sys.stdout.reconfigure(encoding="utf-8")
SITE = pathlib.Path(__file__).resolve().parent.parent / "site"
DOMAINE = "https://lacreperieroulante.fr"
problemes = []


def adresse_de(fichier):
    rel = fichier.relative_to(SITE).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel[: -len(".html")]


def existe(chemin):
    chemin = chemin.split("#")[0].split("?")[0]
    if chemin in ("", "/"):
        return (SITE / "index.html").exists()
    p = SITE / chemin.lstrip("/")
    if chemin.endswith("/"):
        return (p / "index.html").exists()
    return p.exists() or p.with_name(p.name + ".html").exists()


pages = {adresse_de(f): f for f in SITE.rglob("*.html") if not f.name.startswith("google")}  # hors fichier de validation Google
entrants = {a: set() for a in pages}
ids = {}

for adresse, f in pages.items():
    s = f.read_text(encoding="utf-8")
    ids[adresse] = set(re.findall(r'\sid="([^"]+)"', s))
    for href in re.findall(r'href="([^"]+)"', s):
        href = html.unescape(href)
        if href.startswith(DOMAINE):
            href = href[len(DOMAINE):] or "/"
        if not href.startswith("/") or href.startswith("//"):
            continue
        if href.endswith((".css", ".js", ".svg", ".woff2", ".avif", ".webp", ".jpg", ".png", ".md", ".txt", ".xml")):
            if not existe(href):
                problemes.append(f"{adresse} : ressource absente {href}")
            continue
        if ".html" in href and "merci" not in href:
            problemes.append(f"{adresse} : lien avec .html {href}")
        if not existe(href):
            problemes.append(f"{adresse} : lien cassé {href}")
            continue
        cible = href.split("#")[0].split("?")[0] or "/"
        if cible in entrants and cible != adresse:
            entrants[cible].add(adresse)
    # canonical = adresse
    can = re.search(r'<link rel="canonical" href="([^"]+)"', s)
    if adresse != "/merci" and (not can or can.group(1) != DOMAINE + adresse):
        problemes.append(f"{adresse} : canonical {can.group(1) if can else 'absente'}")
    for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            json.loads(b)
        except ValueError as e:
            problemes.append(f"{adresse} : JSON-LD invalide ({e})")
    # hreflang réciproque
    for lang, h in re.findall(r'<link rel="alternate" hreflang="(fr|en)" href="([^"]+)"', s):
        autre = h[len(DOMAINE):]
        if autre not in pages:
            problemes.append(f"{adresse} : hreflang {lang} vers une page absente {autre}")
        elif DOMAINE + adresse not in pages[autre].read_text(encoding="utf-8"):
            problemes.append(f"{adresse} : hreflang {lang} non réciproque ({autre})")

# Ancres internes (#id) vers d'autres pages
for adresse, f in pages.items():
    for href in re.findall(r'href="(/[^"#]*)#([^"]+)"', f.read_text(encoding="utf-8")):
        cible = href[0] or "/"
        if cible in ids and href[1] not in ids[cible]:
            problemes.append(f"{adresse} : ancre absente {cible}#{href[1]}")

# Orphelines (hors merci, qui est la cible du formulaire)
for adresse, src in entrants.items():
    if adresse not in ("/", "/merci") and not src:
        problemes.append(f"{adresse} : page orpheline (aucun lien entrant)")

# Sitemap
sitemap = (SITE / "sitemap.xml").read_text(encoding="utf-8")
locs = {l[len(DOMAINE):] for l in re.findall(r"<loc>([^<]+)</loc>", sitemap)}
for adresse in pages:
    if adresse != "/merci" and adresse not in locs:
        problemes.append(f"{adresse} : absente du sitemap")
for l in locs:
    if l not in pages:
        problemes.append(f"sitemap : adresse sans page {l}")

# Versions .md des pages indexables (hors pages légales)
for adresse in pages:
    if adresse in ("/merci", "/mentions-legales", "/politique-de-confidentialite"):
        continue
    md = SITE / ((adresse + "index.md") if adresse.endswith("/") else adresse + ".md").lstrip("/")
    if not md.exists():
        problemes.append(f"{adresse} : version .md absente")

# Balises bien fermées
from html.parser import HTMLParser


class Structure(HTMLParser):
    VIDES = {"meta", "link", "img", "source", "br", "input", "hr", "area", "base", "col", "embed", "param", "track", "wbr",
             "path", "circle", "rect", "line", "polyline", "polygon"}

    def __init__(self):
        super().__init__()
        self.pile, self.erreurs = [], []

    def handle_starttag(self, t, a):
        if t not in self.VIDES:
            self.pile.append(t)

    def handle_endtag(self, t):
        if t in self.VIDES:
            return
        if self.pile and self.pile[-1] == t:
            self.pile.pop()
        else:
            self.erreurs.append(f"</{t}> ligne {self.getpos()[0]}")


for adresse, f in pages.items():
    st = Structure()
    st.feed(f.read_text(encoding="utf-8"))
    if st.erreurs or st.pile:
        problemes.append(f"{adresse} : balises mal imbriquées {st.erreurs[:2]} {st.pile[-2:]}")

print(f"{len(pages)} pages HTML contrôlées")
for a in sorted(entrants):
    print(f"  {a:40} {len(entrants[a]):2} page(s) y mènent")
if problemes:
    print("\nPROBLÈMES :")
    print("\n".join("  - " + p for p in problemes))
    sys.exit(1)
print("\nAucun problème.")
