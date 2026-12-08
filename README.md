# La Crêperie Roulante, site internet

Site vitrine de La Crêperie Roulante (Arnaud Moalic), food truck à crêpes en Finistère et Morbihan.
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
  robots.txt, sitemap.xml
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
