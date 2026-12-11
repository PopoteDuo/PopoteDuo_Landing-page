# Fabrique les pages recettes de la landing (POP-368) à partir de outils/recettes.json :
#   recettes/index.html           la page qui les réunit, sous /bienvenue/recettes
#   recettes/<adresse>.html       une page par recette, sous /bienvenue/recettes/<adresse>
#   sitemap.xml                   l'accueil (FR et EN), puis ces onze pages
#
# À relancer après chaque modification de recettes.json (ou du menu de index.html) :
#     python3 outils/recettes.py
#
# Les icônes viennent de index.html (symboles « p-… » et « i-… ») : pas de copie à tenir à jour.
# Les pages n'existent qu'en français : les mots-clés viennent des recherches françaises.
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://popoteduo.app'
BASE = '/bienvenue'
APP = 'https://popoteduo.app'
PUBLIE = '2026-12-11'  # date de publication des recettes, pour les données structurées et le sitemap
V_CSS, V_RCSS, V_JS = 42, 1, 38  # numéros de version des fichiers (cache d'un an) : les monter à chaque changement

# Les 17 gestes de l'appli et l'âge où l'enfant peut les faire (apps/web, POP-264).
AGES = {
    'Laver': 4, 'Verser': 4, 'Mélanger': 4, 'Casser un œuf': 4, 'Étaler': 4,
    'Éplucher à la main': 5, 'Mesurer': 5, 'Couper': 5,
    'Battre au fouet': 7, 'Éplucher à l’économe': 7, 'Râper': 7,
    'Peser': 8, 'Petit couteau': 8,
    'Micro-ondes': 9, 'Remuer sur le feu': 9, 'Le four': 9, 'Lire la recette seul': 9,
}
ICONES = {'Verser': 'p-verser', 'Casser un œuf': 'p-oeuf', 'Mélanger': 'p-melanger', 'Battre au fouet': 'p-melanger',
          'Étaler': 'p-etaler', 'Peser': 'p-peser', 'Mesurer': 'p-verser', 'Le four': 'p-minuteur', 'Micro-ondes': 'p-minuteur'}
ROLES = {'kid': 'À toi', 'adult': 'Au tour de l’adulte', 'together': 'Ensemble'}
SYMBOLES = ['i-arrow', 'i-check', 'i-flame', 'i-voice', 'p-oeuf', 'p-melanger', 'p-peser', 'p-verser', 'p-etaler',
            'p-minuteur', 'p-badge', 'p-carnet', 'p-ecouter', 'p-allergies', 'p-parent', 'p-recettes']


def ap(s):
    """Apostrophe typographique, comme sur le reste du site."""
    return s.replace("'", '’')


def fr(s):
    # Typographie française : espace insécable avant : ; ? ! et dans les guillemets,
    # pour qu'un deux-points ne commence jamais une ligne (« facile : la recette »)
    for x in ':;?!':
        s = s.replace(' ' + x, '\u00a0' + x)
    return s.replace('« ', '«\u00a0').replace(' »', '\u00a0»')


def t(s):
    return html.escape(fr(ap(s)), quote=False)


def a(s):
    return html.escape(fr(ap(s)), quote=True)


def duree(iso):
    m = re.fullmatch(r'PT(?:(\d+)H)?(?:(\d+)M)?', iso)
    h, mn = int(m.group(1) or 0), int(m.group(2) or 0)
    return minutes(h * 60 + mn)


def minutes(n):
    h, mn = divmod(n, 60)
    if not h:
        return f'{mn} min'
    return f'{h} h' + (f' {mn:02d}' if mn else '')


def ld(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def symboles():
    src = (ROOT / 'index.html').read_text(encoding='utf-8')
    out = []
    for sid in SYMBOLES:
        m = re.search(r'^\s*<symbol id="%s".*?</symbol>$' % re.escape(sid), src, re.M | re.S)
        if not m:
            raise SystemExit(f'Symbole {sid} introuvable dans index.html')
        out.append('  ' + m.group(0).strip())
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true">\n' + '\n'.join(out) + '\n</svg>'


def arr():
    return '<span class="arr"><svg><use href="#i-arrow"/></svg></span>'


def tete(title, description, url, image, image_alt, donnees):
    og = ''
    if image:
        og = (f'<meta property="og:image" content="{SITE}{image}">\n<meta property="og:image:width" content="1200">\n'
              f'<meta property="og:image:height" content="800">\n<meta property="og:image:alt" content="{a(image_alt)}">\n')
    else:
        og = (f'<meta property="og:image" content="{SITE}{BASE}/assets/img/og-image.png">\n<meta property="og:image:width" content="1200">\n'
              f'<meta property="og:image:height" content="630">\n')
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>document.documentElement.className+=' js'</script>
<!-- Page générée par outils/recettes.py à partir de outils/recettes.json : ne pas la modifier à la main. -->
<title>{t(title)}</title>
<meta name="description" content="{a(description)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#F5F7F0">
<link rel="icon" href="{BASE}/assets/img/favicon.ico?v=2" sizes="16x16 32x32 48x48">
<link rel="icon" href="{BASE}/assets/img/favicon.svg?v=2" type="image/svg+xml" sizes="any">
<link rel="apple-touch-icon" href="{BASE}/assets/img/apple-touch-icon.png?v=2">
<link rel="canonical" href="{SITE}{url}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Popote Duo">
<meta property="og:locale" content="fr_FR">
<meta property="og:title" content="{a(title)}">
<meta property="og:description" content="{a(description)}">
{og}<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{BASE}/assets/fonts/fredoka-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{BASE}/assets/fonts/nunito-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{BASE}/assets/css/style.css?v={V_CSS}">
<link rel="stylesheet" href="{BASE}/assets/css/recettes.css?v={V_RCSS}">
<script type="application/ld+json">
{ld(donnees)}
</script>
</head>
<body class="page-recettes">
{symboles()}

<a class="skip" href="#contenu">Aller au contenu</a>
'''


def nav():
    return f'''<header class="nav">
  <div class="nav-pill">
    <a class="logo" href="{BASE}" aria-label="Popote Duo, retour à l’accueil">Popote<span>Duo</span></a>
    <ul class="nav-links">
      <li><a href="{BASE}#appli">L’appli</a></li>
      <li><a href="{BASE}#mode-cuisine">Démo</a></li>
      <li><a href="{BASE}/recettes" aria-current="page">Recettes</a></li>
      <li><a href="{BASE}#tarifs">Tarifs</a></li>
      <li><a href="{BASE}#faq">FAQ</a></li>
    </ul>
    <div class="nav-end">
      <a class="btn btn-line btn-s nav-app" href="{APP}/connexion">Se connecter</a>
      <a class="btn btn-ink btn-s nav-signup" href="{APP}/compte"><span class="nav-long">Créer mon compte</span><span class="nav-short">S’inscrire</span></a>
    </div>
  </div>
</header>
'''


def pied(barre=''):
    return f'''<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <a class="logo" href="{BASE}" aria-label="Popote Duo, retour à l’accueil">Popote<span>Duo</span></a>
      <nav aria-label="Pied de page">
        <a href="{BASE}#appli">L’appli</a><a href="{BASE}#mode-cuisine">Démo</a><a href="{BASE}/recettes">Recettes</a><a href="{BASE}#tarifs">Tarifs</a><a href="{BASE}#faq">FAQ</a><a href="{BASE}/politique-de-confidentialite">Confidentialité</a><a href="{BASE}/mentions-legales">Mentions légales</a><a href="#mesure" data-mesure-ouvrir>Mesure d’audience</a>
      </nav>
    </div>
    <p>© 2026 Popote Duo · Photos des recettes&nbsp;: Popote Duo.</p>
  </div>
</footer>
{barre}
<!-- Mesure d'audience (POP-147) : le même bandeau que l'accueil, géré par main.js. -->
<section class="mesure" id="mesure" aria-labelledby="mesure-titre" hidden>
  <img class="mesure-gari" src="{BASE}/assets/img/gari/cookie.svg" alt="" width="240" height="236">
  <div class="mesure-texte">
    <h2 id="mesure-titre">Ici, pas de cookie… sauf celui de Gari&nbsp;!</h2>
    <p>On compte seulement les visites, sans cookie et sans savoir qui vous êtes. <a href="{BASE}/politique-de-confidentialite#audience">En savoir plus</a></p>
  </div>
  <div class="mesure-actions">
    <button type="button" class="btn btn-ink btn-s" data-mesure="oui">Accepter</button>
    <button type="button" class="btn btn-line btn-s" data-mesure="non">Refuser</button>
  </div>
</section>

<script src="{BASE}/assets/js/main.js?v={V_JS}" defer></script>
<script src="{BASE}/assets/js/recettes.js?v={V_RCSS}" defer></script>
</body>
</html>
'''


def fil(items):
    """Fil d'Ariane : visible, et en données structurées."""
    li = []
    for i, (nom, url) in enumerate(items):
        if url:
            li.append(f'<li><a href="{url}">{t(nom)}</a></li>')
        else:
            li.append(f'<li aria-current="page">{t(nom)}</li>')
    html_ = '<nav class="fil" aria-label="Fil d’Ariane"><ol>' + ''.join(li) + '</ol></nav>'
    data = {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': ap(nom), **({'item': SITE + url} if url else {})}
        for i, (nom, url) in enumerate(items)]}
    return html_, data


def photo(r, taille, cls, lazy=False, sizes=None):
    if not r['photo']:
        return f'<div class="{cls} sans-photo"><img src="{BASE}/assets/img/gari/miam.svg" alt="" width="240" height="236"></div>'
    p = f'{BASE}/assets/img/recettes/{r["photo"]}'
    charge = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return (f'<img class="{cls}" src="{p}-{taille}.webp" srcset="{p}-600.webp 600w, {p}-1200.webp 1200w" '
            f'sizes="{sizes or "100vw"}" width="1200" height="800" alt="{a(r["alt"])}"{charge}>')


def app_url(r):
    return f'{APP}/recettes/{r["app"]["slug"]}' if r['app'] else f'{APP}/recettes'


def carte_app(r, id_):
    """Hook 1 : la recette la plus proche, ouverte dans l'appli, sans compte pour commencer."""
    if r['app']:
        quoi = (f'<p class="app-sur">Dans l’appli Popote Duo</p>'
                f'<p class="app-titre">{t(r["app"]["titre"])}<span>{minutes(r["app"]["minutes"])}</span></p>')
        bouton = f'Cuisiner avec Gari{arr()}'
    else:
        quoi = (f'<p class="app-sur">Pas encore dans l’appli</p>'
                f'<p class="app-titre">Plus de 70 recettes en double consigne</p>')
        bouton = f'Voir les recettes de l’appli{arr()}'
    return f'''<div class="app-carte" id="{id_}">
        <img class="app-gari" src="{BASE}/assets/img/gari/chef.svg" alt="" width="240" height="236">
        {quoi}
        <ul class="app-plus">
          <li><svg aria-hidden="true"><use href="#i-voice"/></svg>Gari lit sa consigne à votre enfant, à voix haute</li>
          <li><svg aria-hidden="true"><use href="#i-check"/></svg>Un minuteur qui sonne, un écran qui reste allumé</li>
          <li><svg aria-hidden="true"><use href="#i-flame"/></svg>Le feu, le four et les lames restent à vous</li>
        </ul>
        <a class="btn btn-ink" href="{app_url(r)}" data-app>{bouton}</a>
        <p class="app-fine">Gratuit pendant la bêta, sans compte pour commencer.</p>
      </div>'''


def etape(i, e):
    role = e['role']
    geste = e.get('geste')
    if geste and geste not in AGES:
        raise SystemExit(f'Geste inconnu : {geste}')
    age = AGES[geste] if geste else 0
    enfant = ('Pendant ce temps, l’enfant' if role == 'adult' else 'L’enfant')
    adulte = ('L’adulte' if role == 'adult' else 'L’adulte, à côté')
    c_enfant = f'<div class="consigne c-enfant"><b>{enfant}</b><p data-texte>{t(e["kid"])}</p></div>'
    c_adulte = f'<div class="consigne c-adulte"><b>{adulte}</b><p>{t(e["adult"])}</p></div>'
    duo = c_adulte + c_enfant if role == 'adult' else c_enfant + c_adulte
    pied = []
    if geste:
        pied.append(f'<span class="geste">Geste&nbsp;: {t(geste)} · dès {age}&nbsp;ans</span>')
    if e.get('minuteur'):
        pied.append(f'<span class="minuteur"><svg aria-hidden="true"><use href="#p-minuteur"/></svg>{t(e["minuteur"])}</span>')
    pied_html = f'<p class="etape-pied">{"".join(pied)}</p>' if pied else ''
    attrs = f' data-geste="{a(geste)}" data-age="{age}"' if geste else ''
    return f'''        <li class="r-etape" id="etape-{i}" data-role="{role}"{attrs}>
          <div class="etape-tete"><span class="etape-n" aria-hidden="true">{i}</span><h3>{t(e["titre"])}</h3><span class="role">{ROLES[role]}</span></div>
          <div class="etape-duo">{duo}</div>
          {pied_html}
        </li>'''


def badges(r):
    gestes = []
    for e in r['etapes']:
        g = e.get('geste')
        if g and g not in gestes:
            gestes.append(g)
    out = []
    for g in gestes:
        out.append(f'<li><span class="tuile t-ble"><svg><use href="#{ICONES.get(g, "p-badge")}"/></svg></span>'
                   f'<span><b>{t(g)}</b>badge de geste</span></li>')
    for g in r['gouts']:
        out.append(f'<li><span class="tuile t-rose"><svg><use href="#p-badge"/></svg></span>'
                   f'<span><b>{t(g)}</b>badge du goût</span></li>')
    return '\n'.join('          ' + x for x in out)


def autres(r, toutes):
    i = toutes.index(r)
    suite = toutes[i + 1:] + toutes[:i]
    meme = [x for x in suite if x['categorie'] == r['categorie']]
    choix = (meme + [x for x in suite if x not in meme])[:3]
    cartes = []
    for x in choix:
        cartes.append(f'''        <li><a class="mini" href="{BASE}/recettes/{x["slug"]}">
          {photo(x, 600, "mini-photo", lazy=True, sizes="(min-width: 900px) 360px, 100vw")}
          <span class="mini-titre">{t(x["court"])}</span>
          <span class="mini-meta">{duree(x["total"])} · dès 4&nbsp;ans</span>
        </a></li>''')
    return '\n'.join(cartes)


def page_recette(r, toutes):
    url = f'{BASE}/recettes/{r["slug"]}'
    img = f'{BASE}/assets/img/recettes/{r["photo"]}-1200.webp' if r['photo'] else None
    fil_html, fil_data = fil([('Accueil', BASE), ('Recettes', f'{BASE}/recettes'), (r['court'], None)])
    recipe = {
        '@type': 'Recipe', '@id': f'{SITE}{url}#recette', 'name': ap(r['h1']), 'description': ap(r['description']),
        'author': {'@type': 'Organization', 'name': 'Popote Duo', 'url': f'{SITE}{BASE}'},
        'datePublished': PUBLIE, 'inLanguage': 'fr-FR',
        'prepTime': r['prep'], 'cookTime': r['cook'], 'totalTime': r['total'],
        'recipeYield': ap(r['quantite']), 'recipeCategory': r['recipeCategory'], 'recipeCuisine': 'Française',
        'keywords': ', '.join(ap(k) for k in r['keywords']),
        'recipeIngredient': [ap(x) for x in r['ingredients']],
        'recipeInstructions': [
            {'@type': 'HowToStep', 'name': ap(e['titre']), 'url': f'{SITE}{url}#etape-{i}',
             'text': ap(f'{e["adult"]} {e["kid"]}' if e['role'] == 'adult' else f'{e["kid"]} {e["adult"]}')}
            for i, e in enumerate(r['etapes'], 1)],
    }
    if img:
        # La photo de la page, puis ses recadrages en 16:9, 4:3 et 1:1 que Google recommande (POP-375,
        # fabriqués par outils/recadrer-photos.py).
        recadrages = [f'{BASE}/assets/img/recettes/{r["photo"]}-{f}.webp' for f in ('16x9', '4x3', '1x1')]
        recipe['image'] = [f'{SITE}{img}'] + [f'{SITE}{p}' for p in recadrages
                                             if (ROOT / p.removeprefix(f'{BASE}/')).exists()]
    faq = {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': ap(q), 'acceptedAnswer': {'@type': 'Answer', 'text': ap(rep)}} for q, rep in r['faq']]}
    donnees = {'@context': 'https://schema.org', '@graph': [recipe, faq, fil_data]}

    meta = [('Durée', r['duree']), ('Quantité', r['quantite']), ('Catégorie', r['categorie']), ('Allergènes', r['allergenes'])]
    meta_html = ''.join(f'<div><dt>{k}</dt><dd>{t(v)}</dd></div>' for k, v in meta)
    ingr = '\n'.join(f'          <li>{t(x)}</li>' for x in r['ingredients'])
    etapes = '\n'.join(etape(i, e) for i, e in enumerate(r['etapes'], 1))
    astuces = '\n'.join(f'        <li><b>{t(k)}</b>{"\u00a0: " if not k.endswith("?") else " "}{t(v)}</li>' for k, v in r['astuces'])
    questions = '\n'.join(f'        <details><summary>{t(q)}</summary><p>{t(rep)}</p></details>' for q, rep in r['faq'])
    ages = ''.join(f'<button type="button" data-age-choix="{n}" aria-pressed="false">{n}&nbsp;ans</button>' for n in range(4, 11))
    titre_app = r['app']['titre'] if r['app'] else None
    if titre_app:
        fin_titre = 'Cuisinez-la avec Gari'
        fin_texte = (f'Dans l’appli, la recette s’appelle «&nbsp;{t(titre_app)}&nbsp;». Gari lit à votre enfant sa consigne à voix haute, '
                     'le minuteur sonne tout seul, et chaque geste réussi rejoint son carnet.')
        barre_txt = f'<b>{t(titre_app)}</b> avec Gari'
        barre_btn = 'Essayer'
    else:
        fin_titre = 'Les autres recettes sont dans l’appli'
        fin_texte = ('Les gaufres ne sont pas encore dans l’appli. Plus de 70 recettes y sont déjà, avec la même double consigne, '
                     'et Gari qui lit à votre enfant sa consigne à voix haute.')
        barre_txt = '<b>Plus de 70 recettes</b> avec Gari'
        barre_btn = 'Voir'
    barre = f'''<div class="barre-app" id="barreApp" hidden>
  <p>{barre_txt}<span>Gratuit, sans compte pour commencer</span></p>
  <a class="btn btn-ink btn-s" href="{app_url(r)}" data-app>{barre_btn}</a>
</div>'''

    corps = f'''{nav()}
<main id="contenu">
  <div class="wrap">
    {fil_html}
    <header class="r-tete">
      <div class="r-titre">
        <p class="tag"><span class="dot"></span>Dès 4 ans · en double consigne</p>
        <h1 class="h1 r-h1">{t(r["h1"])}</h1>
        <p class="lead">{t(r["chapo"])}</p>
        <dl class="r-meta">{meta_html}</dl>
      </div>
      {photo(r, 1200, "r-photo", sizes="(min-width: 980px) 560px, 100vw")}
    </header>

    <p class="r-intro">{t(r["intro"])}</p>

    <div class="r-grille">
      <aside class="r-cote">
        <section class="ingredients" id="ingredients" aria-labelledby="ingr-titre">
          <h2 id="ingr-titre">Les ingrédients</h2>
          <ul>
{ingr}
          </ul>
        </section>
      {carte_app(r, "appHaut")}
      </aside>

      <div class="r-corps">
        <section class="duo" aria-labelledby="duo-titre">
          <h2 id="duo-titre">La recette en duo, étape par étape</h2>
          <p class="duo-regle">À chaque étape, l’enfant a sa consigne et l’adulte a la sienne. Le feu, le four et les lames sont pour l’adulte ; le couteau à bout rond s’utilise avec lui.</p>
          <div class="age" data-age>
            <p class="age-q" id="age-q">Quel âge a votre enfant&nbsp;?</p>
            <div class="age-choix" role="group" aria-labelledby="age-q">{ages}</div>
            <p class="age-bilan" aria-live="polite" data-bilan>Choisissez son âge&nbsp;: les gestes qu’il ne peut pas encore faire passent en «&nbsp;Tu regardes&nbsp;», comme dans l’appli.</p>
          </div>
          <ol class="r-etapes">
{etapes}
          </ol>
        </section>

        <section class="r-bloc" aria-labelledby="astuces-titre">
          <h2 id="astuces-titre">Astuces et variantes</h2>
          <ul class="astuces">
{astuces}
          </ul>
        </section>

        <section class="r-bloc faq-list" aria-labelledby="faq-titre">
          <h2 id="faq-titre">Questions fréquentes</h2>
{questions}
        </section>

        <section class="r-bloc" aria-labelledby="badges-titre">
          <h2 id="badges-titre">Les badges à gagner</h2>
          <p class="badges-txt">Dans l’appli, chaque geste réussi compte une fois&nbsp;: au bout de 3 recettes, son écusson se colore dans le carnet de l’enfant. Le badge du goût arrive au premier «&nbsp;J’ai goûté&nbsp;». Un badge n’est jamais perdu, et rien ne s’achète.</p>
          <ul class="r-badges">
{badges(r)}
          </ul>
        </section>
      </div>
    </div>
  </div>

  <section class="r-fin" id="finApp" aria-labelledby="fin-titre">
    <div class="wrap r-fin-in">
      <img src="{BASE}/assets/img/gari/hourra.svg" alt="" width="240" height="236" loading="lazy">
      <div>
        <h2 class="h2" id="fin-titre">{fin_titre}</h2>
        <p class="lead">{fin_texte}</p>
        <a class="btn btn-lime" href="{app_url(r)}" data-app>{"Cuisiner avec Gari" if titre_app else "Voir les recettes de l’appli"}<span class="arr"><svg><use href="#i-arrow"/></svg></span></a>
        <p class="app-fine">Gratuit pendant la bêta, sans compte pour commencer, dans le navigateur.</p>
      </div>
    </div>
  </section>

  <section class="wrap r-autres" aria-labelledby="autres-titre">
    <h2 id="autres-titre">D’autres recettes à faire avec son enfant</h2>
    <ul class="minis">
{autres(r, toutes)}
    </ul>
    <a class="link" href="{BASE}/recettes">Toutes les recettes<svg><use href="#i-arrow"/></svg></a>
  </section>
</main>

'''
    return tete(r['title'], r['description'], url, img, r['alt'], donnees) + corps + pied(barre)


def page_liste(toutes):
    url = f'{BASE}/recettes'
    title = 'Recettes faciles à faire avec son enfant, dès 4 ans | Popote Duo'
    desc = ('Crêpes, cookies, pizza maison, gâteau au yaourt : 10 recettes faciles à faire avec son enfant, '
            'en double consigne. Ce que fait l’enfant, ce que fait l’adulte, dès 4 ans.')
    fil_html, fil_data = fil([('Accueil', BASE), ('Recettes', None)])
    liste = {'@type': 'ItemList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': f'{SITE}{BASE}/recettes/{r["slug"]}', 'name': ap(r['h1'])}
        for i, r in enumerate(toutes)]}
    page = {'@type': 'CollectionPage', '@id': f'{SITE}{url}', 'url': f'{SITE}{url}', 'name': ap(title), 'description': ap(desc),
            'inLanguage': 'fr-FR', 'isPartOf': {'@id': 'https://popoteduo.app/#site'}, 'mainEntity': liste}
    donnees = {'@context': 'https://schema.org', '@graph': [page, fil_data]}

    cartes = []
    for i, r in enumerate(toutes):
        n_enfant = sum(1 for e in r['etapes'] if e['role'] != 'adult')
        cartes.append(f'''      <li class="carte-r{" carte-une" if i == 0 else ""}"><a href="{BASE}/recettes/{r["slug"]}">
        {photo(r, 600, "carte-photo", lazy=i > 1, sizes="(min-width: 900px) 33vw, 100vw")}
        <span class="carte-corps">
          <span class="carte-cat">{t(r["categorie"])}</span>
          <span class="carte-titre">{t(r["h1"])}</span>
          <span class="carte-meta">{duree(r["total"])} · {n_enfant} étapes sur {len(r["etapes"])} pour l’enfant</span>
        </span>
      </a></li>''')
    cartes = '\n'.join(cartes)
    exemple = etape(2, toutes[0]['etapes'][1]).replace('id="etape-2"', 'id="exemple"')

    corps = f'''{nav()}
<main id="contenu">
  <div class="wrap">
    {fil_html}
    <header class="l-tete">
      <p class="tag"><span class="dot"></span>Dès 4 ans · en double consigne</p>
      <h1 class="h1">Recettes faciles à faire avec son enfant</h1>
      <p class="lead">Dix recettes parmi les plus cherchées en France, écrites pour cuisiner à deux&nbsp;: à chaque étape, ce que fait l’enfant et ce que fait l’adulte. Les gestes suivent son âge, et le feu, le four et les lames restent à vous.</p>
    </header>
    <ul class="cartes-r">
{cartes}
    </ul>
  </div>

  <section class="wrap l-duo" aria-labelledby="l-duo-titre">
    <div class="l-duo-txt">
      <p class="num">La double consigne</p>
      <h2 class="h2" id="l-duo-titre">Une consigne pour l’enfant, une pour vous</h2>
      <p class="lead">Chaque recette se lit à deux. L’enfant fait les gestes de son âge&nbsp;: verser, casser un œuf, mélanger, étaler. Vous gardez la poêle, le four et le couteau. Si un geste arrive trop tôt, l’étape devient «&nbsp;Tu regardes&nbsp;»&nbsp;: vous le faites, il observe.</p>
      <a class="btn btn-ink" href="{APP}/recettes" data-app>Voir les recettes de l’appli{arr()}</a>
      <p class="app-fine">Dans l’appli, Gari lit sa consigne à votre enfant, à voix haute. Gratuit pendant la bêta.</p>
    </div>
    <ol class="r-etapes r-exemple" aria-label="Exemple : une étape des crêpes">
{exemple}
    </ol>
  </section>
</main>

'''
    return tete(title, desc, url, None, None, donnees) + corps + pied()


def sitemap(toutes):
    alt = (f'    <xhtml:link rel="alternate" hreflang="fr" href="{SITE}{BASE}"/>\n'
           f'    <xhtml:link rel="alternate" hreflang="en" href="{SITE}{BASE}/en"/>\n'
           f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{BASE}"/>\n')
    urls = [f'  <url>\n    <loc>{SITE}{BASE}</loc>\n    <lastmod>{PUBLIE}</lastmod>\n{alt}  </url>',
            f'  <url>\n    <loc>{SITE}{BASE}/en</loc>\n    <lastmod>2026-12-08</lastmod>\n{alt}  </url>',
            f'  <url>\n    <loc>{SITE}{BASE}/recettes</loc>\n    <lastmod>{PUBLIE}</lastmod>\n  </url>']
    for r in toutes:
        urls.append(f'  <url>\n    <loc>{SITE}{BASE}/recettes/{r["slug"]}</loc>\n    <lastmod>{PUBLIE}</lastmod>\n  </url>')
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!-- Fabriqué par outils/recettes.py : l\'accueil (FR et EN), la page des recettes et une page par recette. -->\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + '\n'.join(urls) + '\n</urlset>\n')


def main():
    toutes = json.loads((ROOT / 'outils' / 'recettes.json').read_text(encoding='utf-8'))['recettes']
    dossier = ROOT / 'recettes'
    dossier.mkdir(exist_ok=True)
    for vieux in dossier.glob('*.html'):
        vieux.unlink()
    for r in toutes:
        (dossier / f'{r["slug"]}.html').write_text(page_recette(r, toutes), encoding='utf-8')
    (dossier / 'index.html').write_text(page_liste(toutes), encoding='utf-8')
    (ROOT / 'sitemap.xml').write_text(sitemap(toutes), encoding='utf-8')
    print(f'{len(toutes)} recettes, la page des recettes et le sitemap sont à jour.')


if __name__ == '__main__':
    main()
