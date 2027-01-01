"""Générateur des pages de contenu de La Crêperie Roulante.

Chaque page s'écrit en Markdown dans contenu/fr/ ou contenu/en/ (en-tête YAML entre deux lignes ---).
Le script produit, dans site/ :
  - la page HTML (même navigation, pied de page, styles et scripts que le reste du site) ;
  - la version Markdown publique de la page (<adresse>.md), lisible par les moteurs IA ;
  - sitemap.xml, llms.txt et en/llms.txt, recalculés à partir de toutes les pages.

Usage, depuis la racine du dépôt :   python outils/generer.py
Puis contrôler :                      python outils/verifier.py

Les pages faites à la main (accueil, menu, mon histoire, pages légales) ne sont pas réécrites :
seules leurs versions .md viennent de contenu/ (gabarit: aucun).
"""
import datetime
import html
import json
import pathlib
import re
import sys

import markdown
import yaml

RACINE = pathlib.Path(__file__).resolve().parent.parent
SITE = RACINE / "site"
CONTENU = RACINE / "contenu"
DOMAINE = "https://lacreperieroulante.fr"
AUJOURDHUI = datetime.date.today().isoformat()
UMAMI_ID = "66b086d4-1168-4fc6-b6b3-bc296248b55a"

sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------------------
# Lecture des sources
# ---------------------------------------------------------------------------

def lire_source(chemin):
    texte = chemin.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", texte, re.S)
    if not m:
        raise SystemExit(f"{chemin} : en-tête YAML manquant")
    # Les textes peuvent contenir « : » : on les met entre guillemets avant lecture YAML.
    entete = re.sub(r'^(\s*(?:titre|description|resume|titre_court|h1|h1_accent|eyebrow|image_alt|nom|type)):[ \t]*([^"\'\[\n].*)$',
                    lambda x: f"{x.group(1)}: {json.dumps(x.group(2).strip(), ensure_ascii=False)}", m.group(1), flags=re.M)
    meta = yaml.safe_load(entete)
    meta["corps"] = m.group(2).strip() + "\n"
    meta["source"] = chemin
    meta.setdefault("gabarit", "page")
    meta["adresse"] = meta["adresse"].strip()
    return meta


def toutes_les_pages():
    pages = []
    for langue in ("fr", "en"):
        for f in sorted((CONTENU / langue).glob("*.md")):
            p = lire_source(f)
            p["lang"] = langue
            pages.append(p)
    return pages


def url(adresse):
    return DOMAINE + adresse


def fichier_html(adresse):
    """/menu -> site/menu.html ; /en/ -> site/en/index.html ; / -> site/index.html"""
    if adresse.endswith("/"):
        return SITE / adresse.strip("/") / "index.html" if adresse != "/" else SITE / "index.html"
    return SITE / (adresse.strip("/") + ".html")


def adresse_md(adresse):
    """/menu -> /menu.md ; / -> /index.md ; /en/ -> /en/index.md"""
    return adresse + "index.md" if adresse.endswith("/") else adresse + ".md"


# ---------------------------------------------------------------------------
# Textes d'interface par langue
# ---------------------------------------------------------------------------

UI = {
    "fr": {
        "html_lang": "fr", "og_locale": "fr_FR", "in_language": "fr-FR",
        "skip": "Aller au contenu", "home": "Accueil", "home_url": "/",
        "brand_small": "Arnaud, traiteur breton", "brand_label": "Accueil, La Crêperie Roulante",
        "nav": [("Événements", "sm-evenements", [
                    ("/evenements", "Tous les événements"),
                    ("/traiteur-crepes", "Traiteur crêpes"),
                    ("/crepier-a-domicile", "Crêpier à domicile"),
                    ("/food-truck-crepes-mariage", "Mariage"),
                    ("/lendemain-de-mariage", "Lendemain de mariage"),
                    ("/traiteur-bapteme", "Baptême"),
                    ("/traiteur-communion", "Communion"),
                    ("/food-truck-anniversaire", "Anniversaire"),
                    ("/fetes-de-famille", "Fêtes de famille"),
                    ("/traiteur-bar-mitzvah", "Bar et bat mitzvah"),
                    ("/food-truck-festival-kermesse", "Festivals et kermesses"),
                    ("/traiteur-crepes-entreprise", "Entreprises et séminaires"),
                    ("/team-building-atelier-crepes", "Team building"),
                    ("/food-truck-salon-inauguration", "Salons et inaugurations"),
                ]),
                ("Zones", "sm-zones", [
                    ("/food-truck-crepes-bretagne", "Carte des villes"),
                    ("/food-truck-crepes-finistere", "Finistère"),
                    ("/creperie-ambulante-concarneau", "Concarneau"),
                    ("/food-truck-crepes-rosporden", "Rosporden"),
                    ("/food-truck-crepes-benodet-fouesnant", "Bénodet et Fouesnant"),
                    ("/food-truck-crepes-quimper", "Quimper"),
                    ("/food-truck-crepes-pont-l-abbe", "Pont-l'Abbé"),
                    ("/food-truck-crepes-quimperle-pont-aven", "Quimperlé et Pont-Aven"),
                    ("/food-truck-crepes-douarnenez", "Douarnenez"),
                    ("/food-truck-crepes-carhaix", "Carhaix-Plouguer"),
                    ("/food-truck-crepes-landerneau", "Landerneau"),
                    ("/food-truck-crepes-brest", "Brest"),
                    ("/food-truck-crepes-morbihan", "Morbihan"),
                    ("/food-truck-crepes-ploemeur-guidel", "Ploemeur et Guidel"),
                    ("/food-truck-crepes-lorient", "Lorient"),
                    ("/food-truck-crepes-hennebont-lanester", "Hennebont et Lanester"),
                    ("/food-truck-crepes-auray", "Auray et Carnac"),
                    ("/food-truck-crepes-vannes", "Vannes"),
                    ("/food-truck-crepes-pontivy", "Pontivy"),
                ]),
                ("/produits-bio-locaux", "Nos produits"), ("/#avis", "Avis"), ("/mon-histoire", "Mon histoire")],
        "appel_flottant": "Appeler Arnaud", "appel_flottant_label": "Appeler Arnaud au 06 14 36 03 27",
        "nav_label": "Navigation principale", "menu_url": "/menu",
        "menu_btn": 'Menus <span class="nav-menu-suite">&amp; tarifs</span>',
        "call_label": "Appeler La Crêperie Roulante", "open_menu": "Ouvrir le menu",
        "ariane": "Fil d'Ariane",
        "cta_titre": "Parlons de votre <em>événement</em>",
        "cta_texte": "Devis gratuit et sur mesure, réponse sous 48 h, aucun engagement avant que tout soit clair.",
        "cta_devis": "Demander un devis", "cta_devis_url": "/#devis",
        "barre_appel": "Appeler", "faq_titre_eyebrow": "Vos questions",
        "liens_eyebrow": "À lire aussi",
        "footer": {
            "services": ("Services", [
                ("/traiteur-crepes", "Traiteur crêpes"),
                ("/crepier-a-domicile", "Crêpier à domicile"),
                ("/food-truck-crepes-mariage", "Mariages"),
                ("/lendemain-de-mariage", "Lendemain de mariage"),
                ("/traiteur-bapteme", "Baptêmes"),
                ("/traiteur-communion", "Communions"),
                ("/food-truck-anniversaire", "Anniversaires"),
                ("/fetes-de-famille", "Fêtes de famille"),
                ("/food-truck-festival-kermesse", "Festivals et kermesses"),
                ("/evenements", "Tous les événements"),
                ("/traiteur-crepes-entreprise", "Entreprises"),
                ("/team-building-atelier-crepes", "Team building"),
                ("/#cours-de-crepes", "Cours de crêpes"),
            ]),
            "decouvrir": ("À découvrir", [("/menu", "Menus et tarifs"), ("/menu#calc", "Estimer mon budget"),
                                          ("/produits-bio-locaux", "Produits bio et locaux"), ("/food-truck-crepes-bretagne", "Carte des villes desservies"),
                                          ("/mon-histoire", "Mon histoire"), ("/mon-histoire#campings", "Les campings partenaires"),
                                          ("/#devis", "Demander un devis")]),
            "contact": "Contact", "zone_titre": "Zone",
            "zone": "Environ 1 h autour de Concarneau<br>De Brest à Vannes",
            "droits": "La Crêperie Roulante · Tous droits réservés",
            "legal": [("/mentions-legales", "Mentions légales"), ("/politique-de-confidentialite", "Politique de confidentialité")],
            "google": "Fiche Google", "autre_langue": ("/en/", "English", "en"),
            "credit": 'Site réalisé par <a href="https://acquisito.fr" target="_blank" rel="noopener">Acquisito</a>',
            "fb": "Facebook de La Crêperie Roulante (nouvel onglet)", "ig": "Instagram de La Crêperie Roulante (nouvel onglet)",
        },
    },
    "en": {
        "html_lang": "en", "og_locale": "en_GB", "in_language": "en-GB",
        "skip": "Skip to content", "home": "Home", "home_url": "/en/",
        "brand_small": "Arnaud, Breton caterer", "brand_label": "Home, La Crêperie Roulante",
        "nav": [("/en/#services", "Services"), ("/en/weddings", "Weddings"), ("/en/#reviews", "Reviews"),
                ("/en/#quote", "Your event"), ("/en/my-story", "My story")],
        "appel_flottant": "Call Arnaud", "appel_flottant_label": "Call Arnaud on +33 6 14 36 03 27",
        "nav_label": "Main navigation", "menu_url": "/en/menu",
        "menu_btn": 'Menus <span class="nav-menu-suite">&amp; prices</span>',
        "call_label": "Call La Crêperie Roulante", "open_menu": "Open the menu",
        "ariane": "Breadcrumb",
        "cta_titre": "Let's talk about your <em>event</em>",
        "cta_texte": "Free tailored quote, reply within 48 hours, no commitment until everything is clear.",
        "cta_devis": "Email me", "cta_devis_url": "mailto:lacreperieroulante@gmail.com?subject=Quote%20request",
        "barre_appel": "Call", "faq_titre_eyebrow": "Your questions",
        "liens_eyebrow": "Read next",
        "footer": {
            "services": ("Services", [("/en/weddings", "Weddings"), ("/en/#services", "Birthdays and family parties"),
                                      ("/en/#services", "Corporate events"), ("/en/#services", "Crêpe-making lessons")]),
            "decouvrir": ("Discover", [("/en/menu", "Menus and prices"), ("/en/my-story", "My story"),
                                       ("/en/my-story#campsites", "Partner campsites"), ("/en/#quote", "Request a quote")]),
            "contact": "Contact", "zone_titre": "Area",
            "zone": "About 1 hour around Concarneau<br>From Brest to Vannes",
            "droits": "La Crêperie Roulante · All rights reserved",
            "legal": [("/mentions-legales", "Legal notice (FR)"), ("/politique-de-confidentialite", "Privacy policy (FR)")],
            "google": "Google profile", "autre_langue": ("/", "Français", "fr"),
            "credit": 'Website by <a href="https://acquisito.fr" target="_blank" rel="noopener">Acquisito</a>',
            "fb": "La Crêperie Roulante on Facebook (new tab)", "ig": "La Crêperie Roulante on Instagram (new tab)",
        },
    },
}

SVG_TEL = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
SVG_MENU = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 3v8a2 2 0 0 0 2 2h0a2 2 0 0 0 2-2V3"/><path d="M9 13v8"/><path d="M17 21V3c-2 1.5-3 4-3 7 0 2 1 3 3 3"/></svg>'
SVG_FLECHE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 12h14"/><path d="M12 5l7 7-7 7"/></svg>'
SVG_FB = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M13.5 21v-7.5h2.5l.4-3h-2.9V8.6c0-.9.3-1.5 1.5-1.5h1.5V4.4c-.3 0-1.2-.1-2.2-.1-2.2 0-3.7 1.3-3.7 3.8v2.4H8v3h2.6V21h2.9z"/></svg>'
SVG_IG = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="0.6" fill="currentColor"/></svg>'

# ---------------------------------------------------------------------------
# Images : <picture> AVIF puis WebP, largeurs lues dans site/images
# ---------------------------------------------------------------------------

def largeurs(base):
    ws = []
    for f in (SITE / "images").glob(base + "-*.webp"):
        m = re.match(re.escape(base) + r"-(\d+)\.webp$", f.name)
        if m and (SITE / "images" / f"{base}-{m.group(1)}.avif").exists():
            ws.append(int(m.group(1)))
    if not ws:
        raise SystemExit(f"Image introuvable en AVIF + WebP : {base}")
    return sorted(ws)


def dimensions(base, w):
    from PIL import Image
    return Image.open(SITE / "images" / f"{base}-{w}.webp").size


def picture(base, alt, sizes, eager=False, classe=""):
    ws = largeurs(base)
    grand = ws[-1]
    w, h = dimensions(base, grand)
    avif = ", ".join(f"/images/{base}-{x}.avif {x}w" for x in ws)
    webp = ", ".join(f"/images/{base}-{x}.webp {x}w" for x in ws)
    charge = 'loading="eager" decoding="sync" fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    cl = f' class="{classe}"' if classe else ""
    return (f'<picture><source type="image/avif" srcset="{avif}" sizes="{sizes}">'
            f'<img{cl} src="/images/{base}-{grand}.webp" srcset="{webp}" sizes="{sizes}" width="{w}" height="{h}" '
            f'alt="{html.escape(alt, quote=True)}" {charge}></picture>')


# ---------------------------------------------------------------------------
# Corps : Markdown -> HTML, avec blocs maison
#   {{image: base | texte alternatif | légende}}
#   {{carte}} liste des pages villes ; visuel: carte (en-tête) remplace la photo par contenu/carte-zones.svg
#   {{prix}}  tableau des 4 formules, repris des tarifs du site
#   ## Questions fréquentes / ## Frequently asked questions -> accordéon + FAQPage
# ---------------------------------------------------------------------------

FORMULES = {
    "fr": [("Complète", "16,90 €", "10,90 €", "œuf, jambon, fromage ; crêpes beurre-sucre, Nutella, confiture du jardin"),
           ("Forestier", "19,90 €", "11,90 €", "+ champignons cuisinés et chèvre ; chocolat, caramel au beurre salé maison"),
           ("Rennais", "20,90 €", "11,90 €", "2 galettes saucisses fermières, oignons confits ; crêpes du Forestier"),
           ("Gourmand", "23,90 €", "12,90 €", "+ oignons confits, saumon fumé, andouille ; banane, chantilly, miel, crêpe flambée")],
    "en": [("Complète", "€16.90", "€10.90", "egg, ham, cheese; crêpes with butter and sugar, Nutella, home-made jam"),
           ("Forestier", "€19.90", "€11.90", "+ cooked mushrooms and goat's cheese; chocolate, home-made salted butter caramel"),
           ("Rennais", "€20.90", "€11.90", "2 farm sausage galettes, onion confit; Forestier crêpes"),
           ("Gourmand", "€23.90", "€12.90", "+ onion confit, smoked salmon, andouille; banana, whipped cream, honey, flambéed crêpe")],
}


def tableau_prix(lang):
    if lang == "fr":
        tete = "<tr><th scope=\"col\">Formule à volonté</th><th scope=\"col\">Adulte</th><th scope=\"col\">Enfant (&lt; 12 ans)</th><th scope=\"col\">Ce qu'elle comprend</th></tr>"
        lien = '<p class="prix-note">Formules à partir de 30 invités. Détail des garnitures et options sur la page <a class="lien-texte" href="/menu">menus et tarifs</a>, estimation immédiate avec le <a class="lien-texte" href="/menu#calc">calculateur de devis</a>.</p>'
    else:
        tete = "<tr><th scope=\"col\">All-you-can-eat menu</th><th scope=\"col\">Adult</th><th scope=\"col\">Child (under 12)</th><th scope=\"col\">What it includes</th></tr>"
        lien = '<p class="prix-note">Menus from 30 guests. Full fillings and options on the <a class="lien-texte" href="/en/menu">menus and prices</a> page.</p>'
    lignes = "".join(f"<tr><th scope=\"row\">{n}</th><td>{a}</td><td>{e}</td><td>{d}</td></tr>" for n, a, e, d in FORMULES[lang])
    return f'<div class="tableau-defile"><table class="tableau-prix"><thead>{tete}</thead><tbody>{lignes}</tbody></table></div>{lien}'


def villes_par_departement():
    """Pages villes du menu Zones, rangées par département."""
    zones = next(e[2] for e in UI["fr"]["nav"] if len(e) == 3 and e[1] == "sm-zones")
    groupes = []
    for h, t in zones:
        if t in ("Finistère", "Morbihan"):
            groupes.append((h, t, []))
        elif groupes:
            groupes[-1][2].append((h, t))
    return groupes


def carte_villes():
    svg = (CONTENU / "carte-zones.svg").read_text(encoding="utf-8").strip()
    listes = "".join(
        f'<div class="carte-groupe"><h3><a class="lien-texte" href="{h}">{t}</a></h3><ul>'
        + "".join(f'<li><a href="{a}">{n}</a></li>' for a, n in villes) + "</ul></div>"
        for h, t, villes in villes_par_departement())
    return (f'<figure class="carte-villes">{svg}<figcaption>Zone approximative : environ une heure de route autour de Concarneau. '
            f'Touchez une ville pour ouvrir sa page. Contours : IGN.</figcaption></figure>'), f'<div class="carte-listes">{listes}</div>'


def carte_villes_md():
    return "\n".join(f"- [{t}]({h}) : " + ", ".join(f"[{n}]({a})" for a, n in villes) + "."
                     for h, t, villes in villes_par_departement())


def rendre_corps(page):
    corps = page["corps"]
    lang = page["lang"]
    titre_faq = "Questions fréquentes" if lang == "fr" else "Frequently asked questions"
    faq = []
    if f"## {titre_faq}" in corps:
        corps, bloc = corps.split(f"## {titre_faq}", 1)
        for q in re.split(r"^### ", bloc, flags=re.M)[1:]:
            question, _, reponse = q.partition("\n")
            faq.append((question.strip(), reponse.strip()))
    corps = re.sub(r"\n> \*\*", "\n>\n> **", corps)  # auteur de l'avis : paragraphe à part
    md = markdown.Markdown(extensions=["tables", "attr_list"])
    h = md.convert(corps)
    h = h.replace("<table>", '<div class="tableau-defile"><table>').replace("</table>", "</table></div>")
    h = re.sub(r"<p>\{\{prix\}\}</p>", lambda m: tableau_prix(lang), h)
    h = re.sub(r"<p>\{\{carte\}\}</p>", lambda m: carte_villes()[1], h)
    h = intitules_cellules(h, lang)

    def img(m):
        parts = [x.strip() for x in html.unescape(m.group(1)).split("|")]
        base, alt = parts[0], parts[1]
        cap = parts[2] if len(parts) > 2 else ""
        fig = picture(base, alt, "(max-width: 900px) calc(100vw - 48px), 820px")
        return f'<figure class="prose-figure">{fig}' + (f"<figcaption>{cap}</figcaption>" if cap else "") + "</figure>"
    h = re.sub(r"<p>\{\{image:(.*?)\}\}</p>", img, h)
    h = re.sub(r'<a href="(/[^"]*)">', r'<a class="lien-texte" href="\1">', h)
    return h, faq


def rendre_faq(faq, lang, prefixe="faqp"):
    if not faq:
        return ""
    titre = "Questions fréquentes" if lang == "fr" else "Frequently asked questions"
    items = []
    for i, (q, r) in enumerate(faq, 1):
        rh = markdown.markdown(r)
        rh = re.sub(r'<a href="(/[^"]*)">', r'<a class="lien-texte" href="\1">', rh)
        items.append(f'''      <div class="faq-item">
        <h3><button class="faq-q" type="button" aria-expanded="false" aria-controls="{prefixe}-r{i}" id="{prefixe}-q{i}">
          {html.escape(q)}
          <span class="faq-icon" aria-hidden="true">+</span>
        </button></h3>
        <div class="faq-a" id="{prefixe}-r{i}" role="region" aria-labelledby="{prefixe}-q{i}">{rh}</div>
      </div>''')
    return f'''<section class="faq faq-page" id="faq">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow">{UI[lang]["faq_titre_eyebrow"]}</span>
      <h2>{titre}</h2>
    </div>
    <div class="faq-list">
{chr(10).join(items)}
    </div>
  </div>
</section>'''


def rendre_liens(page, index):
    liens = page.get("liens") or []
    if not liens:
        return ""
    cartes = []
    for l in liens:
        cible = index.get(l)
        if cible is None:
            raise SystemExit(f"{page['source'].name} : lien vers une page inconnue {l}")
        cartes.append(f'<a class="carte-lien" href="{l}"><span class="carte-lien-titre">{html.escape(cible["titre_court"])}</span>'
                      f'<span class="carte-lien-texte">{html.escape(cible["resume"])}</span></a>')
    return f'''<section class="liens-page">
  <div class="wrap">
    <div class="section-head"><span class="eyebrow">{UI[page["lang"]]["liens_eyebrow"]}</span></div>
    <div class="cartes-liens">{"".join(cartes)}</div>
  </div>
</section>'''


# ---------------------------------------------------------------------------
# JSON-LD
# ---------------------------------------------------------------------------

def json_ld(page, faq, index):
    lang = page["lang"]
    u = url(page["adresse"])
    graph = []
    typ = page.get("type_page", "WebPage")
    noeud = {"@type": typ, "@id": u + "#page", "url": u, "name": page["titre_court"],
             "description": page["description"], "isPartOf": {"@id": DOMAINE + "/#site"},
             "inLanguage": UI[lang]["in_language"],
             "about": {"@id": DOMAINE + "/#entreprise"}}
    graph.append(noeud)
    if page.get("service"):
        s = page["service"]
        graph.append({"@type": "Service", "@id": u + "#service", "name": s["nom"], "serviceType": s.get("type", s["nom"]),
                      "description": page["description"], "url": u,
                      "provider": {"@id": DOMAINE + "/#entreprise"},
                      "areaServed": [{"@type": "City", "name": v} for v in
                                     ["Concarneau", "Quimper", "Brest", "Landerneau", "Carhaix-Plouguer", "Lorient", "Pontivy", "Vannes"]],
                      "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": "16.90", "highPrice": "23.90",
                                 "unitText": "par personne" if lang == "fr" else "per person"}})
    # Fil d'Ariane
    chaine = []
    p = page
    while p:
        chaine.insert(0, p)
        p = index.get(p.get("parent")) if p.get("parent") else None
    items = [{"@type": "ListItem", "position": 1, "name": UI[lang]["home"], "item": url(UI[lang]["home_url"])}]
    for i, c in enumerate(chaine, 2):
        if c["adresse"] == UI[lang]["home_url"]:
            continue
        items.append({"@type": "ListItem", "position": len(items) + 1, "name": c["titre_court"], "item": url(c["adresse"])})
    if len(items) > 1:
        graph.append({"@type": "BreadcrumbList", "itemListElement": items})
    if faq:
        graph.append({"@type": "FAQPage", "@id": u + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", r).replace("**", "")}}
            for q, r in faq]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Gabarit HTML
# ---------------------------------------------------------------------------

def intitules_cellules(h, lang):
    """Chaque cellule reçoit l'intitulé de sa colonne (data-label) : les tableaux s'affichent en cartes sur téléphone."""
    region = "Tableau" if lang == "fr" else "Table"

    def un_tableau(m):
        t = m.group(0)
        entetes = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<th[^>]*>(.*?)</th>", t.split("</thead>")[0], re.S)] if "</thead>" in t else []
        if not entetes:
            return t
        corps = t.split("</thead>", 1)

        def ligne(lm):
            i = [0]

            def cellule(cm):
                lab = entetes[i[0]] if i[0] < len(entetes) else ""
                i[0] += 1
                lab = html.escape(html.unescape(lab or ""), quote=True)
                return f'<{cm.group(1)}{cm.group(2)} data-label="{lab}">'
            return re.sub(r"<(td|th)((?:\s[^>]*)?)>", cellule, lm.group(0))
        corps[1] = re.sub(r"<tr[^>]*>.*?</tr>", ligne, corps[1], flags=re.S)
        return "</thead>".join(corps)
    h = re.sub(r"<table.*?</table>", un_tableau, h, flags=re.S)
    return h.replace('<div class="tableau-defile">', f'<div class="tableau-defile" tabindex="0" role="region" aria-label="{region}">')


def ariane(page, index):
    lang = page["lang"]
    chaine = []
    p = page.get("parent")
    while p:
        chaine.insert(0, index[p])
        p = index[p].get("parent")
    li = [f'<li><a href="{UI[lang]["home_url"]}">{UI[lang]["home"]}</a></li>']
    li += [f'<li><a href="{c["adresse"]}">{html.escape(c["titre_court"])}</a></li>' for c in chaine if c["adresse"] != UI[lang]["home_url"]]
    li.append(f'<li><span aria-current="page">{html.escape(page["titre_court"])}</span></li>')
    return f'<nav class="ariane" aria-label="{UI[lang]["ariane"]}"><ol>{"".join(li)}</ol></nav>'


SVG_CHEVRON = '<svg class="chevron" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 9l6 6 6-6"/></svg>'


def liens_nav(lang, adresse=None, actif=None):
    """Liste du menu principal. Sert aux pages générées et, entre les marqueurs nav:debut et nav:fin, aux pages faites main."""
    items = []
    for entree in UI[lang]["nav"]:
        if len(entree) == 3:
            label, ident, sous = entree
            dedans = any(h in (adresse, actif) for h, _ in sous)
            sli = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == adresse else ""}>{t}</a></li>' for h, t in sous)
            items.append(f'<li class="nav-groupe{" actif" if dedans else ""}"><button type="button" class="nav-deroule" aria-expanded="false" aria-controls="{ident}">{label}{SVG_CHEVRON}</button>'
                         f'<ul class="sous-menu{" sous-menu-large" if len(sous) > 8 else ""}" id="{ident}">{sli}</ul></li>')
        else:
            href, label = entree
            cur = ' aria-current="page"' if href in (adresse, actif) else ""
            items.append(f'<li><a href="{href}"{cur}>{label}</a></li>')
    return "<!-- nav:debut -->" + "".join(items) + "<!-- nav:fin -->"


def appel_flottant(lang):
    ui = UI[lang]
    return (f'<!-- appel:debut --><a class="appel-flottant" href="tel:+33614360327" aria-label="{ui["appel_flottant_label"]}">'
            f'{SVG_TEL}<span>{ui["appel_flottant"]}</span></a><!-- appel:fin -->')


def nav(page):
    ui = UI[page["lang"]]
    items = [liens_nav(page["lang"], page["adresse"], page.get("nav_actif"))]
    return f'''<header class="nav" id="nav">
  <div class="nav-inner">
    <a href="{ui["home_url"]}" class="brand" aria-label="{ui["brand_label"]}">
      {picture("logo-creperie-roulante", "", "56px", eager=True, classe="brand-logo")}
      <div class="brand-name">
        La Crêperie Roulante
        <small>{ui["brand_small"]}</small>
      </div>
    </a>
    <nav aria-label="{ui["nav_label"]}">
      <ul class="nav-links" id="navLinks">
        {"".join(items)}
      </ul>
    </nav>
    <div class="nav-actions">
      <a href="{ui["menu_url"]}" class="nav-menu">{SVG_MENU}<span>{ui["menu_btn"]}</span></a>
      <a href="tel:+33614360327" class="nav-cta" aria-label="{ui["call_label"]}">
        {SVG_TEL}
        <span>06 14 36 03 27</span>
      </a>
    </div>

    <button class="hamburger" id="hamburger" aria-label="{ui["open_menu"]}" aria-expanded="false" aria-controls="navLinks">
      <span></span><span></span><span></span>
    </button>
  </div>
</header>'''


CARTE_GOOGLE = ("https://www.google.com/maps/embed?pb=!1m14!1m8!1m3!1d600000!2d-3.7!3d47.98!3m2!1i1024!2i768!4f13.1"
                "!3m3!1m2!1s0x4810db355b4f5cb3%3A0x4170044be6b9806b!2sLa%20Cr%C3%AAperie%20Roulante!5e0")
FICHE_GOOGLE = "https://www.google.com/maps?cid=4715273533896884331"
CARTE_TXT = {
    "fr": ("Carte Google de la zone de La Crêperie Roulante", "Afficher la carte Google",
           "En l'affichant, vous acceptez que Google reçoive votre adresse IP et dépose des cookies. "
           '<a href="/politique-de-confidentialite#carte">En savoir plus</a>', "Ouvrir la fiche dans Google Maps"),
    "en": ("Google map of the area served by La Crêperie Roulante", "Show the Google map",
           "By showing it, you agree that Google receives your IP address and sets cookies. "
           '<a href="/politique-de-confidentialite#carte">Learn more (FR)</a>', "Open the profile in Google Maps"),
}


def carte_google(lang, classe):
    """Carte Google chargée au clic seulement : rien n'est demandé à Google avant l'accord du visiteur."""
    titre, bouton, note, fiche = CARTE_TXT[lang]
    return (f'<div class="carte-google {classe}"><div class="carte-google-cadre" data-carte="{CARTE_GOOGLE}!3m2!1s{lang}!2sfr" data-titre="{titre}">'
            f'<img src="/images/carte-apercu.svg" alt="" width="830" height="600" loading="lazy" decoding="async">'
            f'<div class="carte-google-accord"><button type="button" class="btn btn-primary">{bouton}</button><p>{note}</p></div></div>'
            f'<p class="carte-google-lien"><a href="{FICHE_GOOGLE}" target="_blank" rel="noopener">{fiche}</a></p></div>')


def carte_pied(lang):
    return f'<!-- carte-pied:debut -->{carte_google(lang, "carte-google-pied")}<!-- carte-pied:fin -->'


def footer(page):
    ui = UI[page["lang"]]
    f = ui["footer"]

    def col(cle, label_aria):
        titre, liens = f[cle]
        li = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == page["adresse"] else ""}>{t}</a></li>' for h, t in liens)
        return f'''      <nav class="footer-col" aria-label="{label_aria}">
        <h2 class="footer-titre">{titre}</h2>
        <ul>{li}</ul>
      </nav>'''
    autre_href, autre_txt, autre_lang = f["autre_langue"]
    if page.get("alternate"):
        autre_href = page["alternate"]
    legal = "".join(f'<a href="{h}">{t}</a>' for h, t in f["legal"])
    return f'''<footer>
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <div class="footer-brand-head">
          {picture("logo-creperie-roulante", "", "50px", classe="footer-brand-logo")}
          <h2 class="footer-brand-titre">La Crêperie Roulante</h2>
        </div>
      </div>
{col("services", f["services"][0])}
{col("decouvrir", f["decouvrir"][0])}
      <div class="footer-col">
        <h2 class="footer-titre">{f["contact"]}</h2>
        <address>
          <strong>Arnaud Moalic</strong><br>
          29900 Concarneau<br>
          <a href="tel:+33614360327">06 14 36 03 27</a><br>
          <a href="mailto:lacreperieroulante@gmail.com">lacreperieroulante@gmail.com</a>
        </address>
        <p class="footer-reseaux"><a href="https://www.facebook.com/MoalicArnaud/" target="_blank" rel="noopener" aria-label="{f["fb"]}">{SVG_FB}</a><a href="https://www.instagram.com/la_creperie_roulante/" target="_blank" rel="noopener" aria-label="{f["ig"]}">{SVG_IG}</a></p>
      </div>
      <div class="footer-col">
        <h2 class="footer-titre">{f["zone_titre"]}</h2>
        <p class="footer-zone">{f["zone"]}</p>
      </div>
    </div>
    {carte_pied(page["lang"])}
    <div class="footer-bottom">
      <span>© <span class="annee"></span> {f["droits"]}</span>
      <div class="footer-liens">
        {legal}
        <a href="https://share.google/anN87UgCsGuSDMUtO" target="_blank" rel="noopener">{f["google"]}</a>
        <a href="{autre_href}" hreflang="{autre_lang}" lang="{autre_lang}">{autre_txt}</a>
      </div>
    </div>
    <p class="footer-credit">{f["credit"]}</p>
  </div>
</footer>'''


def head(page, ld):
    ui = UI[page["lang"]]
    u = url(page["adresse"])
    img = page.get("image", "roulotte-arnaud-au-comptoir")
    og = page.get("og_image", "og-accueil.jpg")
    alternates = ""
    if page.get("alternate"):
        fr, en = (page["adresse"], page["alternate"]) if page["lang"] == "fr" else (page["alternate"], page["adresse"])
        alternates = (f'<link rel="alternate" hreflang="fr" href="{url(fr)}">\n'
                      f'<link rel="alternate" hreflang="en" href="{url(en)}">\n'
                      f'<link rel="alternate" hreflang="x-default" href="{url(fr)}">\n')
    ws = largeurs(img)
    pre = ", ".join(f"/images/{img}-{x}.avif {x}w" for x in ws)
    preload_img = "" if page.get("visuel") == "carte" else (
        f'<link rel="preload" as="image" type="image/avif" href="/images/{img}-{ws[-1]}.avif" imagesrcset="{pre}" '
        f'imagesizes="(max-width: 900px) calc(100vw - 48px), 1000px" fetchpriority="high">\n')
    return f'''<!DOCTYPE html>
<html lang="{ui["html_lang"]}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(page["titre"])}</title>
<meta name="description" content="{html.escape(page["description"], quote=True)}">
<meta name="robots" content="index, follow">
<meta name="author" content="Arnaud Moalic">
<link rel="canonical" href="{u}">
{alternates}<link rel="alternate" type="text/markdown" href="{url(adresse_md(page["adresse"]))}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">

<meta property="og:site_name" content="La Crêperie Roulante">
<meta property="og:locale" content="{ui["og_locale"]}">
<meta property="og:type" content="website">
<meta property="og:url" content="{u}">
<meta property="og:title" content="{html.escape(page["titre"], quote=True)}">
<meta property="og:description" content="{html.escape(page["description"], quote=True)}">
<meta property="og:image" content="{DOMAINE}/images/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(page["titre"], quote=True)}">
<meta name="twitter:description" content="{html.escape(page["description"], quote=True)}">
<meta name="twitter:image" content="{DOMAINE}/images/{og}">

<link rel="preload" as="font" type="font/woff2" href="/assets/fonts/fraunces-romain-var.woff2" crossorigin>
{preload_img}<link rel="stylesheet" href="/assets/styles.css">
<script>document.documentElement.className += ' js';</script>
<script type="speculationrules">
{{
  "prerender": [{{
    "where": {{ "href_matches": "/*" }},
    "eagerness": "moderate"
  }}]
}}
</script>
<script>
/* Umami : chargé seulement quand la page est vraiment affichée, jamais pendant un préchargement */
(function () {{
  function charger() {{
    var s = document.createElement('script');
    s.defer = true;
    s.src = 'https://cloud.umami.is/script.js';
    s.setAttribute('data-website-id', '{UMAMI_ID}');
    s.setAttribute('data-domains', 'lacreperieroulante.fr,www.lacreperieroulante.fr');
    document.head.appendChild(s);
  }}
  if (document.prerendering) document.addEventListener('prerenderingchange', charger, {{ once: true }});
  else charger();
}})();
</script>

<script type="application/ld+json">
{ld}
</script>
</head>'''


def rendre_page(page, index):
    lang = page["lang"]
    ui = UI[lang]
    corps, faq = rendre_corps(page)
    ld = json_ld(page, faq, index)
    h1 = html.escape(page["h1"])
    if page.get("h1_accent"):
        h1 = h1.replace(html.escape(page["h1_accent"]), f'<span class="accent">{html.escape(page["h1_accent"])}</span>', 1)
    eyebrow = f'<span class="eyebrow">{html.escape(page["eyebrow"])}</span>' if page.get("eyebrow") else ""
    chapo = markdown.markdown(page["chapo"]).replace("<p>", '<p class="page-chapo">', 1) if page.get("chapo") else ""
    image = page.get("image", "roulotte-arnaud-au-comptoir")
    carte = page.get("visuel") == "carte"
    hero_img = picture(image, page.get("image_alt", ""), "(max-width: 900px) calc(100vw - 48px), 1000px", eager=True)
    return f'''{head(page, ld)}
<body class="p-contenu">

<a href="#contenu" class="skip-link">{ui["skip"]}</a>

{nav(page)}

<main id="contenu">
<section class="story-hero page-hero">
  <div class="wrap">
    {ariane(page, index) if page["adresse"] != UI[page["lang"]]["home_url"] else ""}
    {eyebrow}
    <h1>{h1}</h1>
    {chapo}
    <div class="page-hero-ctas">
      <a href="{ui["cta_devis_url"]}" class="btn btn-primary">{ui["cta_devis"]} {SVG_FLECHE}</a>
      <a href="tel:+33614360327" class="btn btn-ghost">{SVG_TEL} 06 14 36 03 27</a>
    </div>
  </div>
</section>

<div class="wrap page-hero-image">
  {carte_villes()[0] if carte else f'<figure class="page-hero-figure">{hero_img}</figure>'}
</div>

<section class="page-contenu">
  <div class="wrap">
    <div class="prose">
{corps}
    </div>
  </div>
</section>

{rendre_faq(faq, lang)}

{rendre_liens(page, index)}

<section class="bandeau-devis" id="{"quote" if lang == "en" else "devis-page"}">
  <div class="wrap">
    <h2>{ui["cta_titre"]}</h2>
    <p>{ui["cta_texte"]}</p>
    <div class="page-hero-ctas">
      <a href="{ui["cta_devis_url"]}" class="btn btn-primary">{ui["cta_devis"]} {SVG_FLECHE}</a>
      <a href="tel:+33614360327" class="btn btn-ghost">{SVG_TEL} 06 14 36 03 27</a>
    </div>
  </div>
</section>
</main>

{footer(page)}

{appel_flottant(page["lang"])}
<div class="barre-appel">
  <a class="barre-appel-btn barre-appel-tel" href="tel:+33614360327">{SVG_TEL}{ui["barre_appel"]}</a>
  <a class="barre-appel-btn barre-appel-devis" href="{ui["cta_devis_url"]}">{ui["cta_devis"]}</a>
</div>

<script src="/assets/lenis.min.js" defer></script>
<script src="/assets/script.js" defer></script>
</body>
</html>
'''


def synchroniser_pages_main(pages):
    """Recopie le menu, le bouton d'appel et les cartes dans les pages faites main (entre leurs marqueurs)."""
    for p in pages:
        if p["gabarit"] != "aucun":
            continue
        f = fichier_html(p["adresse"])
        if not f.exists():
            continue
        s = f.read_text(encoding="utf-8")
        avant = s
        s = re.sub(r"<!-- nav:debut -->.*?<!-- nav:fin -->", lambda m: liens_nav(p["lang"], p["adresse"], p.get("nav_actif")), s, flags=re.S)
        s = re.sub(r"<!-- appel:debut -->.*?<!-- appel:fin -->", lambda m: appel_flottant(p["lang"]), s, flags=re.S)
        s = re.sub(r"<!-- carte-pied:debut -->.*?<!-- carte-pied:fin -->", lambda m: carte_pied(p["lang"]), s, flags=re.S)
        s = re.sub(r"<!-- carte-accueil:debut -->.*?<!-- carte-accueil:fin -->",
                   lambda m: f'<!-- carte-accueil:debut -->{carte_google(p["lang"], "carte-google-accueil")}<!-- carte-accueil:fin -->', s, flags=re.S)
        if s != avant:
            f.write_text(s, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------------------
# Version Markdown publique de chaque page
# ---------------------------------------------------------------------------

def version_md(page):
    lang = page["lang"]
    corps = page["corps"]
    if "{{prix}}" in corps:
        if lang == "fr":
            t = "| Formule à volonté | Adulte | Enfant (< 12 ans) | Ce qu'elle comprend |\n|---|---|---|---|\n"
        else:
            t = "| All-you-can-eat menu | Adult | Child (under 12) | What it includes |\n|---|---|---|---|\n"
        t += "".join(f"| {n} | {a} | {e} | {d} |\n" for n, a, e, d in FORMULES[lang])
        corps = corps.replace("{{prix}}", t.strip())
    corps = corps.replace("{{carte}}", carte_villes_md())
    corps = re.sub(r"\{\{image:.*?\}\}\n?", "", corps)
    corps = re.sub(r"\]\((/[^)]*)\)", lambda m: "](" + DOMAINE + m.group(1) + ")", corps)
    corps = re.sub(r"\n{3,}", "\n\n", corps)
    if lang == "fr":
        pied = (f"\n---\n\nLa Crêperie Roulante · Arnaud Moalic, food truck crêpes et traiteur à Concarneau (29900), depuis 2013.  \n"
                f"Téléphone : +33 6 14 36 03 27 · E-mail : lacreperieroulante@gmail.com · Devis gratuit : {DOMAINE}/#devis  \n"
                f"Page web : {url(page['adresse'])} · Mise à jour : {AUJOURDHUI}\n")
    else:
        pied = (f"\n---\n\nLa Crêperie Roulante · Arnaud Moalic, crêpe food truck and caterer in Concarneau (29900), Brittany, France, since 2013.  \n"
                f"Phone: +33 6 14 36 03 27 · Email: lacreperieroulante@gmail.com  \n"
                f"Web page: {url(page['adresse'])} · Updated: {AUJOURDHUI}\n")
    if page.get("gabarit") == "aucun":
        entete, chapo = "", ""
    else:
        entete = f"# {page['h1']}\n\n"
        chapo = (page.get("chapo", "").strip() + "\n\n") if page.get("chapo") else ""
    return entete + chapo + corps.strip() + "\n" + pied


# ---------------------------------------------------------------------------
# sitemap.xml et llms.txt
# ---------------------------------------------------------------------------

def sitemap(pages):
    lignes = []
    for p in sorted(pages, key=lambda p: (-float(p.get("priorite", 0.6)), p["adresse"])):
        alt = ""
        if p.get("alternate"):
            fr, en = (p["adresse"], p["alternate"]) if p["lang"] == "fr" else (p["alternate"], p["adresse"])
            alt = (f'\n    <xhtml:link rel="alternate" hreflang="fr" href="{url(fr)}"/>'
                   f'\n    <xhtml:link rel="alternate" hreflang="en" href="{url(en)}"/>')
        lignes.append(f'  <url>\n    <loc>{url(p["adresse"])}</loc>\n    <lastmod>{p.get("lastmod", AUJOURDHUI)}</lastmod>'
                      f'\n    <priority>{p.get("priorite", 0.6)}</priority>{alt}\n  </url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(lignes) + "\n</urlset>\n")


def llms(pages, lang):
    tete = (CONTENU / f"llms-{lang}.md").read_text(encoding="utf-8").strip()
    groupes = {}
    for p in pages:
        if p["lang"] == lang and p.get("llms_groupe"):
            groupes.setdefault(p["llms_groupe"], []).append(p)
    ordre = ["Pages principales", "Événements", "Entreprises", "Zones", "Guides",
             "Main pages", "Events", "Companies"]
    out = [tete, ""]
    for g in sorted(groupes, key=lambda g: ordre.index(g) if g in ordre else 99):
        out.append(f"## {g}\n")
        for p in sorted(groupes[g], key=lambda p: -float(p.get("priorite", 0.6))):
            out.append(f"- [{p['titre_court']}]({url(adresse_md(p['adresse']))}): {p['resume']}")
        out.append("")
    autre = "en" if lang == "fr" else "fr"
    if lang == "fr":
        out.append("## Other language\n")
        out.append(f"- [English version / llms.txt in English]({DOMAINE}/en/llms.txt)")
    else:
        out.append("## Version française\n")
        out.append(f"- [Site en français / llms.txt en français]({DOMAINE}/llms.txt)")
    return "\n".join(out).strip() + "\n"


# ---------------------------------------------------------------------------

def main():
    pages = toutes_les_pages()
    index = {p["adresse"]: p for p in pages}
    if len(index) != len(pages):
        raise SystemExit("Deux sources ont la même adresse")
    for p in pages:
        if p.get("alternate") and p["alternate"] not in index:
            raise SystemExit(f"{p['source'].name} : alternate inconnu {p['alternate']}")
        if p.get("parent") and p["parent"] not in index:
            raise SystemExit(f"{p['source'].name} : parent inconnu {p['parent']}")
    n = 0
    for p in pages:
        if p["gabarit"] == "page":
            f = fichier_html(p["adresse"])
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(rendre_page(p, index), encoding="utf-8", newline="\n")
            n += 1
        if p.get("md", True):
            md = SITE / adresse_md(p["adresse"]).lstrip("/")
            md.parent.mkdir(parents=True, exist_ok=True)
            md.write_text(version_md(p), encoding="utf-8", newline="\n")
    synchroniser_pages_main(pages)
    (SITE / "sitemap.xml").write_text(sitemap([p for p in pages if not p.get("hors_sitemap")]), encoding="utf-8", newline="\n")
    (SITE / "llms.txt").write_text(llms(pages, "fr"), encoding="utf-8", newline="\n")
    (SITE / "en").mkdir(exist_ok=True)
    (SITE / "en" / "llms.txt").write_text(llms(pages, "en"), encoding="utf-8", newline="\n")
    print(f"{n} pages HTML, {len(pages)} versions .md, sitemap ({len(pages)} adresses), llms.txt FR et EN")


if __name__ == "__main__":
    main()
