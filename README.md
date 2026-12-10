# La Crêperie Roulante, site internet

Site vitrine de La Crêperie Roulante (Arnaud Moalic), food truck à crêpes autour de Concarneau, de Brest à Vannes.
En ligne sur https://lacreperieroulante.fr

Réalisation : Acquisito. Les comptes GitHub, Netlify et Umami de ce site appartiennent à La Crêperie Roulante.

## Fonctionnement

- Site statique en HTML, CSS et JavaScript natifs, sans framework ni étape de construction.
- Hébergement Netlify, relié à ce dépôt : chaque modification envoyée sur la branche `main` est mise en ligne automatiquement, en une minute environ.
- Netlify publie uniquement le dossier `site/` (voir `netlify.toml`).
- Toute modification passe par ce dépôt. Plus de dépôt manuel par Netlify Drop, sinon les deux versions divergent.

## Structure

```
site/
  index.html                        accueil (formulaire de devis, avis, FAQ, JSON-LD)
  menu.html                         menus, tarifs, options et calculateur de devis
  mon-histoire.html
  mentions-legales.html
  politique-de-confidentialite.html
  merci.html                        page affichée après l'envoi du formulaire
  assets/styles.css                 toute la mise en forme
  assets/script.js                  interactions, calculateur, formulaire, événements Umami
  assets/lenis.min.js               défilement fluide (ordinateur uniquement)
  assets/fonts/                     polices hébergées sur le site (aucun appel à Google Fonts)
  images/                           chaque image en AVIF et WebP, en plusieurs largeurs
  videos/
  _headers                          en-têtes de sécurité et de cache (lu par Netlify)
  robots.txt, sitemap.xml          sitemap.xml et llms.txt sont recalculés par outils/generer.py
  evenements.html, food-truck-crepes-mariage.html, ...   pages générées depuis contenu/fr/
  en/                               version anglaise, générée depuis contenu/en/
  *.md                              versions Markdown des pages (moteurs IA)
```

## Règles à respecter

- **Images** : balise `<picture>` avec une source AVIF puis WebP, attributs `width` et `height` renseignés, `alt` descriptif. Pas d'image en base64 dans le code.
- **Polices** : uniquement celles de `assets/fonts/`. Ne pas ajouter de lien vers Google Fonts ou un autre service tiers.
- **Formulaire de devis** : envoyé par Web3Forms (clé publique dans `index.html`), avec un champ anti-robot `botcheck` et une redirection vers `merci.html`. Ne pas changer la clé ni retirer ces éléments.
- **Mesure d'audience** : Umami, chargé par un petit script dans le `<head>` de chaque page. Événements suivis dans `assets/script.js` : `clic-devis`, `appel-telephone`, `reseau-social`, `visite-engagee`, `calculateur-utilise`.
- **Pages légales** : tout nouvel outil tiers (mesure d'audience, publicité, carte, vidéo, chat, police externe, etc.) doit être déclaré dans `politique-de-confidentialite.html` et `mentions-legales.html` avant sa mise en ligne. Un outil qui dépose des cookies non essentiels impose en plus un bandeau de consentement.
- **Accessibilité** : niveau WCAG 2.2 AA (contrastes, zones cliquables d'au moins 24 px, navigation au clavier).
- **Référencement** : penser à mettre à jour `sitemap.xml` (date `lastmod`) et le JSON-LD de `index.html` quand le contenu change.

## Tester en local

Depuis le dossier du dépôt :

```
python -m http.server 8791 --directory site
```

puis ouvrir http://localhost:8791

Les liens internes utilisent les adresses sans extension (`/menu`, `/mon-histoire`), servies par Netlify depuis les fichiers `.html`. Le serveur Python ne fait pas cette correspondance : pour cliquer dans le site en local, utiliser plutôt `npx serve site` (adresses sans extension prises en charge).

## Adresses et redirections

- Chaque page a une seule adresse, sans `.html` : liens internes, balise canonical, sitemap et JSON-LD l'emploient tous.
- `site/_redirects` renvoie en 301 les anciennes adresses `.html` (et `/index.html`) vers ces adresses.
- `merci.html` garde son adresse : c'est la cible du formulaire de devis.

## Pages de contenu (générées)

Les pages d'événements, d'entreprises, de zones et la version anglaise s'écrivent en Markdown dans `contenu/` :

```
contenu/fr/<page>.md      pages françaises (en-tête YAML entre deux lignes ---, puis le texte)
contenu/en/<page>.md      pages anglaises (/en/...)
contenu/llms-fr.md        en-tête de site/llms.txt
contenu/llms-en.md        en-tête de site/en/llms.txt
outils/generer.py         fabrique les pages HTML, leurs versions .md, sitemap.xml et les deux llms.txt
outils/verifier.py        contrôle liens internes, pages orphelines, sitemap, hreflang, JSON-LD et balises
outils/serveur_local.py   serveur de test qui applique _redirects comme Netlify
```

Pour ajouter une page :

1. Copier une page proche dans `contenu/fr/`, changer `adresse`, les textes et `liens` (pages liées affichées en bas).
2. La rattacher : la citer dans `liens` d'au moins une page existante, et dans le texte de sa page mère. Aucune page ne doit rester orpheline.
3. Lancer `python outils/generer.py` puis `python outils/verifier.py` (dépendances : `pip install markdown pyyaml pillow`).
4. Tester avec `python outils/serveur_local.py site` (http://localhost:8791), puis ouvrir une pull request.

Blocs utilisables dans le texte : `{{prix}}` (tableau des 4 formules, tarifs du site) et `{{image: nom-de-base | texte alternatif | légende}}` (image existante de `site/images`, en AVIF et WebP). Une section `## Questions fréquentes` (ou `## Frequently asked questions`) suivie de `### question` devient l'accordéon FAQ, balisé en FAQPage.

Les pages faites à la main (accueil, menu, mon histoire, pages légales, merci) ne sont pas réécrites par le générateur : seules leurs versions `.md` et leurs entrées de sitemap viennent de `contenu/` (`gabarit: aucun`). Si leurs tarifs ou leurs textes changent, mettre aussi à jour `contenu/fr/accueil.md`, `menu.md` ou `mon-histoire.md`, et `FORMULES` dans `outils/generer.py`.

## Versions Markdown et llms.txt

Chaque page indexable a une version Markdown à la même adresse suivie de `.md` (`/menu.md`, `/index.md`, `/en/weddings.md`). Elles servent aux moteurs IA, sont listées dans `llms.txt` (français) et `en/llms.txt` (anglais), et sont exclues de l'index Google par `X-Robots-Tag: noindex` dans `_headers`.

## Version anglaise

Les pages anglaises sont sous `/en/`. Chaque paire de pages équivalentes porte des balises `hreflang` réciproques (fr, en, x-default vers le français) et le lien de langue du pied de page pointe vers la page équivalente.
