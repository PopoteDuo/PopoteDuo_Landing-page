# Fabrique les pages recettes de la landing, en français (POP-368) et en anglais :
#   recettes/index.html             la page qui les réunit, sous /bienvenue/recettes
#   recettes/<adresse>.html         une page par recette, sous /bienvenue/recettes/<adresse>
#   en/recipes/index.html           la même chose en anglais, sous /bienvenue/en/recipes
#   en/recipes/<address>.html       une page par recette, sous /bienvenue/en/recipes/<address>
#   sitemap.xml                     l'accueil (FR et EN), puis toutes ces pages, reliées par langue
#
# À relancer après chaque modification de recettes.json, de recipes-en.json (ou du menu de index.html) :
#     python3 outils/recettes.py
#
# Le français est la source : outils/recettes.json. L'anglais (outils/recipes-en.json) ne traduit que les
# textes ; les photos, les temps, les rôles, les gestes et le lien vers l'appli viennent de la recette française.
# Les icônes viennent de index.html (symboles « p-… » et « i-… ») : pas de copie à tenir à jour.
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://popoteduo.app'
BASE = '/bienvenue'
APP = 'https://popoteduo.app'
PUBLIE = '2026-12-11'  # date de publication des recettes, pour les données structurées et le sitemap
PUBLIE_EN = '2026-12-11'
V_CSS, V_RCSS, V_JS = 42, 4, 38  # numéros de version des fichiers (cache d'un an) : les monter à chaque changement

# Les 17 gestes de l'appli et l'âge où l'enfant peut les faire (apps/web, POP-264).
AGES = {
    'Laver': 4, 'Verser': 4, 'Mélanger': 4, 'Casser un œuf': 4, 'Étaler': 4,
    'Éplucher à la main': 5, 'Mesurer': 5, 'Couper': 5,
    'Battre au fouet': 7, 'Éplucher à l’économe': 7, 'Râper': 7,
    'Peser': 8, 'Petit couteau': 8,
    'Micro-ondes': 9, 'Remuer sur le feu': 9, 'Le four': 9, 'Lire la recette seul': 9,
}
GESTES_EN = {
    'Laver': 'Wash', 'Verser': 'Pour', 'Mélanger': 'Mix', 'Casser un œuf': 'Crack an egg', 'Étaler': 'Spread',
    'Éplucher à la main': 'Peel by hand', 'Mesurer': 'Measure', 'Couper': 'Cut',
    'Battre au fouet': 'Whisk', 'Éplucher à l’économe': 'Use a peeler', 'Râper': 'Grate',
    'Peser': 'Weigh', 'Petit couteau': 'Small knife',
    'Micro-ondes': 'Microwave', 'Remuer sur le feu': 'Stir on the hob', 'Le four': 'The oven', 'Lire la recette seul': 'Read the recipe alone',
}
ICONES = {'Verser': 'p-verser', 'Casser un œuf': 'p-oeuf', 'Mélanger': 'p-melanger', 'Battre au fouet': 'p-melanger',
          'Étaler': 'p-etaler', 'Peser': 'p-peser', 'Mesurer': 'p-verser', 'Le four': 'p-minuteur', 'Micro-ondes': 'p-minuteur'}
SYMBOLES = ['i-arrow', 'i-check', 'i-up', 'i-flame', 'i-voice', 'p-oeuf', 'p-melanger', 'p-peser', 'p-verser', 'p-etaler',
            'p-minuteur', 'p-badge', 'p-carnet', 'p-ecouter', 'p-allergies', 'p-parent', 'p-recettes']

# Les textes de l'interface, par langue. Les textes des recettes sont dans les fichiers JSON.
UI = {
    'fr': {
        'lang': 'fr', 'locale': 'fr_FR', 'inLanguage': 'fr-FR', 'cuisine': 'Française',
        'accueil': BASE, 'liste': f'{BASE}/recettes', 'dossier': 'recettes',
        'skip': 'Aller au contenu', 'logo': 'Popote Duo, retour à l’accueil', 'langue': 'Langue',
        'nav': ['L’appli', 'Démo', 'Recettes', 'Tarifs', 'FAQ'],
        'connexion': 'Se connecter', 'compte_long': 'Créer mon compte', 'compte_court': 'S’inscrire',
        'pied_aria': 'Pied de page', 'confidentialite': ('Confidentialité', f'{BASE}/politique-de-confidentialite'),
        'mentions': ('Mentions légales', f'{BASE}/mentions-legales'), 'audience': 'Mesure d’audience',
        'copyright': '© 2026 Popote Duo · Photos des recettes&nbsp;: Popote Duo.',
        'mesure_titre': 'Ici, pas de cookie… sauf celui de Gari&nbsp;!',
        'mesure_txt': 'On compte seulement les visites, sans cookie et sans savoir qui vous êtes.',
        'mesure_plus': 'En savoir plus', 'accepter': 'Accepter', 'refuser': 'Refuser',
        'fil_aria': 'Fil d’Ariane', 'fil_accueil': 'Accueil', 'fil_recettes': 'Recettes',
        'roles': {'kid': 'À toi', 'adult': 'Au tour de l’adulte', 'together': 'Ensemble'},
        'enfant': 'L’enfant', 'enfant_pendant': 'Pendant ce temps, l’enfant', 'adulte': 'L’adulte', 'adulte_cote': 'L’adulte, à côté',
        'geste': lambda g, n: f'Geste&nbsp;: {g} · dès {n}&nbsp;ans',
        'app_sur': 'Dans l’appli Popote Duo', 'app_pas': 'Pas encore dans l’appli', 'app_pas_titre': 'Plus de 70 recettes en double consigne',
        'app_plus': 'Gari lit sa consigne à votre enfant, à voix haute. Les gestes suivent son âge, et les ingrédients passent dans votre liste de courses.',
        'cuisiner': 'Cuisiner avec Gari', 'voir_appli': 'Voir les recettes de l’appli',
        'app_fine': 'Gratuit pendant la bêta, sans compte pour commencer.',
        'meta': ['Durée', 'Pour', 'Âge', 'Allergènes'], 'age_min': 'dès 4 ans',
        'ingredients': 'Les ingrédients', 'ingr_appli': 'Dans l’appli, ces ingrédients s’ajoutent à votre liste de courses en un geste.',
        'duo_titre': 'La recette en duo, étape par étape',
        'duo_regle': 'À chaque étape, l’enfant a sa consigne et l’adulte a la sienne. Le feu, le four et les lames sont pour l’adulte ; le couteau à bout rond s’utilise avec lui.',
        'duo_appli': 'Dans l’appli, les étapes suivent son âge. Vous l’indiquez une fois, et un geste trop tôt pour lui devient «&nbsp;Tu regardes&nbsp;»&nbsp;: vous le faites, il observe. Ici, chaque étape dit simplement à partir de quel âge.',
        'astuces': 'Astuces et variantes', 'faq': 'Questions fréquentes', 'badges': 'Les badges à gagner',
        'badges_txt': 'Dans l’appli, chaque geste réussi compte une fois&nbsp;: au bout de 3 recettes, son écusson se colore dans le carnet de l’enfant. Le badge du goût arrive au premier «&nbsp;J’ai goûté&nbsp;». Un badge n’est jamais perdu, et rien ne s’achète.',
        'gout': 'Goût&nbsp;:', 'sep': ' : ',
        'fin_titre': 'Cuisinez-la avec Gari',
        'fin_texte': lambda n: f'Dans l’appli, la recette s’appelle «&nbsp;{n}&nbsp;». Gari lit à votre enfant sa consigne à voix haute, le minuteur sonne tout seul, et chaque geste réussi rejoint son carnet.',
        'fin_pas_titre': 'Les autres recettes sont dans l’appli',
        'fin_pas_texte': lambda c: f'Les {c.lower()} ne sont pas encore dans l’appli. Plus de 70 recettes y sont déjà, avec la même double consigne, et Gari qui lit à votre enfant sa consigne à voix haute.',
        'barre': lambda n: f'<b>{n}</b> avec Gari', 'barre_pas': '<b>Plus de 70 recettes</b> avec Gari',
        'barre_fine': 'Gratuit, sans compte pour commencer', 'essayer': 'Essayer', 'voir': 'Voir',
        'fin_fine': 'Gratuit pendant la bêta, sans compte pour commencer, dans le navigateur.',
        'autres': 'D’autres recettes à faire avec son enfant', 'mini_age': 'dès 4&nbsp;ans', 'toutes': 'Toutes les recettes',
        'l_title': 'Recettes faciles à faire avec son enfant, dès 4 ans | Popote Duo',
        'l_desc': 'Crêpes, cookies, pizza maison, gâteau au yaourt : 10 recettes faciles à faire avec son enfant, en double consigne. Ce que fait l’enfant, ce que fait l’adulte, dès 4 ans.',
        'l_h1': 'Recettes faciles à faire avec son enfant',
        'l_lead': 'Dix recettes parmi les plus cherchées en France, écrites pour cuisiner à deux&nbsp;: à chaque étape, ce que fait l’enfant et ce que fait l’adulte. Les gestes suivent son âge, et le feu, le four et les lames restent à vous.',
        'l_meta': lambda n, tot: f'{n} étapes sur {tot} pour l’enfant',
        'l_num': 'La double consigne', 'l_h2': 'Une consigne pour l’enfant, une pour vous',
        'l_duo': 'Chaque recette se lit à deux. L’enfant fait les gestes de son âge&nbsp;: verser, casser un œuf, mélanger, étaler. Vous gardez la poêle, le four et le couteau. Si un geste arrive trop tôt, l’étape devient «&nbsp;Tu regardes&nbsp;»&nbsp;: vous le faites, il observe.',
        'l_fine': 'Dans l’appli, Gari lit sa consigne à votre enfant, à voix haute. Gratuit pendant la bêta.',
        'l_exemple': 'Exemple : une étape des crêpes',
    },
    'en': {
        'lang': 'en', 'locale': 'en_GB', 'inLanguage': 'en', 'cuisine': 'French',
        'accueil': f'{BASE}/en', 'liste': f'{BASE}/en/recipes', 'dossier': 'en/recipes',
        'skip': 'Skip to content', 'logo': 'Popote Duo, back to home', 'langue': 'Language',
        'nav': ['The app', 'Demo', 'Recipes', 'Pricing', 'FAQ'],
        'connexion': 'Log in', 'compte_long': 'Create my account', 'compte_court': 'Sign up',
        'pied_aria': 'Footer', 'confidentialite': ('Privacy', f'{BASE}/en/privacy'),
        'mentions': ('Legal notice', f'{BASE}/en/legal-notice'), 'audience': 'Visitor stats',
        'copyright': '© 2026 Popote Duo · Recipe photos: Popote Duo.',
        'mesure_titre': 'No cookies here… except Gari’s!',
        'mesure_txt': 'We only count visits, without cookies and without knowing who you are.',
        'mesure_plus': 'Learn more', 'accepter': 'Accept', 'refuser': 'Decline',
        'fil_aria': 'Breadcrumb', 'fil_accueil': 'Home', 'fil_recettes': 'Recipes',
        'roles': {'kid': 'Your turn', 'adult': 'Grown-up’s turn', 'together': 'Together'},
        'enfant': 'Child', 'enfant_pendant': 'Meanwhile, the child', 'adulte': 'Grown-up', 'adulte_cote': 'Grown-up, alongside',
        'geste': lambda g, n: f'Skill: {g} · age {n}+',
        'app_sur': 'In the Popote Duo app', 'app_pas': 'Not in the app yet', 'app_pas_titre': '70+ recipes with one instruction each',
        'app_plus': 'Gari reads your child their instruction out loud. The steps follow their age, and the ingredients go onto your shopping list.',
        'cuisiner': 'Cook with Gari', 'voir_appli': 'See the app’s recipes',
        'app_fine': 'Free during the beta, no account needed to start.',
        'meta': ['Time', 'Makes', 'Age', 'Allergens'], 'age_min': 'from 4',
        'ingredients': 'Ingredients', 'ingr_appli': 'In the app, these ingredients go onto your shopping list in one tap.',
        'duo_titre': 'Cook it together, step by step',
        'duo_regle': 'At each step, the child has an instruction and so does the grown-up. Heat, the oven and blades are for the grown-up; the round-ended knife is used with them.',
        'duo_appli': 'In the app, the steps follow your child’s age. You set it once, and a skill that comes too early becomes “Just watch”: you do it, they watch. Here, each step simply shows the age it suits.',
        'astuces': 'Tips and variations', 'faq': 'Frequently asked questions', 'badges': 'Badges to earn',
        'badges_txt': 'In the app, each skill counts once per recipe: after 3 recipes, its badge fills with colour in your child’s notebook. The taste badge comes with the first “I tasted it”. A badge is never lost, and nothing is for sale.',
        'gout': 'Taste:', 'sep': ': ',
        'fin_titre': 'Cook it with Gari',
        'fin_texte': lambda n: f'In the app, the recipe is called “{n}”. Gari reads your child their instruction out loud, the timer rings on its own, and every skill they manage goes into their notebook.',
        'fin_pas_titre': 'More recipes in the app',
        'fin_pas_texte': lambda c: f'{c} aren’t in the app yet. Over 70 recipes are already there, with the same two instructions per step, and Gari reading your child theirs out loud.',
        'barre': lambda n: f'<b>{n}</b> with Gari', 'barre_pas': '<b>70+ recipes</b> with Gari',
        'barre_fine': 'Free, no account needed to start', 'essayer': 'Try it', 'voir': 'See',
        'fin_fine': 'Free during the beta, no account needed to start, in your browser.',
        'autres': 'More recipes to make with your child', 'mini_age': 'age 4+', 'toutes': 'All recipes',
        'l_title': 'Easy recipes to cook with your child, from age 4 | Popote Duo',
        'l_desc': 'Crêpes, cookies, homemade pizza, banana bread: 10 easy recipes to make with your child, with one instruction for them and one for you, from age 4.',
        'l_h1': 'Easy recipes to cook with your child',
        'l_lead': 'Ten family favourites, written for two cooks: at each step, what the child does and what the grown-up does. The skills follow their age, and heat, the oven and blades stay with you.',
        'l_meta': lambda n, tot: f'{n} of {tot} steps for the child',
        'l_num': 'Two instructions per step', 'l_h2': 'One instruction for your child, one for you',
        'l_duo': 'Each recipe is read by two. The child does the skills for their age: pouring, cracking an egg, mixing, spreading. You keep the pan, the oven and the knife. If a skill comes too early, the step becomes “Just watch”: you do it, they watch.',
        'l_fine': 'In the app, Gari reads your child their instruction out loud. Free during the beta.',
        'l_exemple': 'Example: one step of the crêpes',
    },
}
L = 'fr'  # la langue de la page en cours de fabrication


def u(cle):
    return UI[L][cle]


def ap(s):
    """Apostrophe typographique, comme sur le reste du site."""
    return s.replace("'", '’')


def fr(s):
    # Typographie française : espace insécable avant : ; ? ! et dans les guillemets,
    # pour qu'un deux-points ne commence jamais une ligne (« facile : la recette »)
    if L != 'fr':
        return s
    for x in ':;?!':
        s = s.replace(' ' + x, ' ' + x)
    return s.replace('« ', '« ').replace(' »', ' »')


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
    n = '\u00a0'  # espace insécable : « 1 h 05 » ne se coupe pas en fin de ligne
    if not h:
        return f'{mn}{n}min'
    if L == 'en':
        return f'{h}{n}hr' + (f' {mn}{n}min' if mn else '')
    return f'{h}{n}h' + (f'{n}{mn:02d}' if mn else '')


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


def tete(title, description, url, image, image_alt, donnees, paires):
    """paires : l'adresse de la même page dans chaque langue, pour les liens hreflang."""
    if image:
        og = (f'<meta property="og:image" content="{SITE}{image}">\n<meta property="og:image:width" content="1200">\n'
              f'<meta property="og:image:height" content="800">\n<meta property="og:image:alt" content="{a(image_alt)}">\n')
    else:
        og = (f'<meta property="og:image" content="{SITE}{BASE}/assets/img/{"og-image-en" if L == "en" else "og-image"}.png">\n'
              f'<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n')
    autre = 'en' if L == 'fr' else 'fr'
    alternates = ''.join(f'<link rel="alternate" hreflang="{lg}" href="{SITE}{paires[lg]}">\n' for lg in ('fr', 'en'))
    alternates += f'<link rel="alternate" hreflang="x-default" href="{SITE}{paires["fr"]}">\n'
    return f'''<!doctype html>
<html lang="{u("lang")}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>document.documentElement.className+=' js'</script>
<!-- Page générée par outils/recettes.py à partir de outils/recettes.json (et recipes-en.json) : ne pas la modifier à la main. -->
<title>{t(title)}</title>
<meta name="description" content="{a(description)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#F5F7F0">
<link rel="icon" href="{BASE}/assets/img/favicon.ico?v=2" sizes="16x16 32x32 48x48">
<link rel="icon" href="{BASE}/assets/img/favicon.svg?v=2" type="image/svg+xml" sizes="any">
<link rel="apple-touch-icon" href="{BASE}/assets/img/apple-touch-icon.png?v=2">
<link rel="canonical" href="{SITE}{url}">
{alternates}<meta property="og:url" content="{SITE}{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Popote Duo">
<meta property="og:locale" content="{u("locale")}">
<meta property="og:locale:alternate" content="{UI[autre]["locale"]}">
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

<a class="skip" href="#contenu">{u("skip")}</a>
'''


def selecteur(paires):
    """Le sélecteur FR / EN mène à la même recette dans l'autre langue."""
    if L == 'fr':
        return (f'<div class="lang" role="group" aria-label="Langue"><span class="on" aria-current="true">FR</span>'
                f'<a href="{paires["en"]}" hreflang="en" lang="en" data-lang="en" title="English version">EN</a></div>')
    return (f'<div class="lang" role="group" aria-label="Language"><a href="{paires["fr"]}" hreflang="fr" lang="fr" data-lang="fr" '
            f'title="Version française">FR</a><span class="on" aria-current="true">EN</span></div>')


def nav(paires):
    acc = u('accueil')
    n = u('nav')
    return f'''<header class="nav">
  <div class="nav-pill">
    <a class="logo" href="{acc}" aria-label="{u("logo")}">Popote<span>Duo</span></a>
    <ul class="nav-links">
      <li><a href="{acc}#appli">{n[0]}</a></li>
      <li><a href="{acc}#mode-cuisine">{n[1]}</a></li>
      <li><a href="{u("liste")}" aria-current="page">{n[2]}</a></li>
      <li><a href="{acc}#tarifs">{n[3]}</a></li>
      <li><a href="{acc}#faq">{n[4]}</a></li>
    </ul>
    <div class="nav-end">
      {selecteur(paires)}
      <a class="btn btn-line btn-s nav-app" href="{APP}/connexion">{u("connexion")}</a>
      <a class="btn btn-ink btn-s nav-signup" href="{APP}/compte"><span class="nav-long">{u("compte_long")}</span><span class="nav-short">{u("compte_court")}</span></a>
    </div>
  </div>
</header>
'''


def pied(barre=''):
    acc = u('accueil')
    n = u('nav')
    conf, ment = u('confidentialite'), u('mentions')
    return f'''<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <a class="logo" href="{acc}" aria-label="{u("logo")}">Popote<span>Duo</span></a>
      <nav aria-label="{u("pied_aria")}">
        <a href="{acc}#appli">{n[0]}</a><a href="{acc}#mode-cuisine">{n[1]}</a><a href="{u("liste")}">{n[2]}</a><a href="{acc}#tarifs">{n[3]}</a><a href="{acc}#faq">{n[4]}</a><a href="{conf[1]}">{conf[0]}</a><a href="{ment[1]}">{ment[0]}</a><a href="#mesure" data-mesure-ouvrir>{u("audience")}</a>
      </nav>
    </div>
    <p>{u("copyright")}</p>
  </div>
</footer>
{barre}
<!-- Mesure d'audience (POP-147) : le même bandeau que l'accueil, géré par main.js. -->
<section class="mesure" id="mesure" aria-labelledby="mesure-titre" hidden>
  <img class="mesure-gari" src="{BASE}/assets/img/gari/cookie.svg" alt="" width="240" height="236">
  <div class="mesure-texte">
    <h2 id="mesure-titre">{u("mesure_titre")}</h2>
    <p>{u("mesure_txt")} <a href="{conf[1]}#audience">{u("mesure_plus")}</a></p>
  </div>
  <div class="mesure-actions">
    <button type="button" class="btn btn-ink btn-s" data-mesure="oui">{u("accepter")}</button>
    <button type="button" class="btn btn-line btn-s" data-mesure="non">{u("refuser")}</button>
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
    html_ = f'<nav class="fil" aria-label="{u("fil_aria")}"><ol>' + ''.join(li) + '</ol></nav>'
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
        quoi = (f'<p class="app-sur">{u("app_sur")}</p>'
                f'<p class="app-titre">{t(r["app"]["titre"])}<span>{minutes(r["app"]["minutes"])}</span></p>')
        bouton = f'{u("cuisiner")}{arr()}'
    else:
        quoi = (f'<p class="app-sur">{u("app_pas")}</p>'
                f'<p class="app-titre">{u("app_pas_titre")}</p>')
        bouton = f'{u("voir_appli")}{arr()}'
    return f'''<div class="app-carte" id="{id_}">
        <img class="app-gari" src="{BASE}/assets/img/gari/chef.svg" alt="" width="240" height="236">
        {quoi}
        <p class="app-plus">{u("app_plus")}</p>
        <a class="btn btn-ink" href="{app_url(r)}" data-app>{bouton}</a>
        <p class="app-fine">{u("app_fine")}</p>
      </div>'''


def nom_geste(g):
    return GESTES_EN[g] if L == 'en' else g


def etape(i, e):
    role = e['role']
    geste = e.get('geste')
    if geste and geste not in AGES:
        raise SystemExit(f'Geste inconnu : {geste}')
    age = AGES[geste] if geste else 0
    enfant = u('enfant_pendant') if role == 'adult' else u('enfant')
    adulte = u('adulte') if role == 'adult' else u('adulte_cote')
    c_enfant = f'<div class="consigne c-enfant"><b>{enfant}</b><p>{t(e["kid"])}</p></div>'
    c_adulte = f'<div class="consigne c-adulte"><b>{adulte}</b><p>{t(e["adult"])}</p></div>'
    duo = c_adulte + c_enfant if role == 'adult' else c_enfant + c_adulte
    pied_ = []
    if geste:
        pied_.append(f'<span class="geste">{u("geste")(t(nom_geste(geste)), age)}</span>')
    if e.get('minuteur'):
        pied_.append(f'<span class="minuteur"><svg aria-hidden="true"><use href="#p-minuteur"/></svg>{t(e["minuteur"])}</span>')
    pied_html = f'<p class="etape-pied">{"".join(pied_)}</p>' if pied_ else ''
    return f'''        <li class="r-etape" id="etape-{i}" data-role="{role}">
          <div class="etape-tete"><span class="etape-n" aria-hidden="true">{i}</span><h3>{t(e["titre"])}</h3><span class="role">{u("roles")[role]}</span></div>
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
                   f'<b>{t(nom_geste(g))}</b></li>')
    for g in r['gouts']:
        out.append(f'<li><span class="tuile t-rose"><svg><use href="#p-badge"/></svg></span>'
                   f'<span>{u("gout")}</span><b>{t(g)}</b></li>')
    return '\n'.join('          ' + x for x in out)


def autres(r, toutes):
    i = toutes.index(r)
    suite = toutes[i + 1:] + toutes[:i]
    meme = [x for x in suite if x['recipeCategory'] == r['recipeCategory']]
    choix = (meme + [x for x in suite if x not in meme])[:3]
    cartes = []
    for x in choix:
        cartes.append(f'''        <li><a class="mini" href="{u("liste")}/{x["slug"]}">
          {photo(x, 600, "mini-photo", lazy=True, sizes="(min-width: 900px) 360px, 100vw")}
          <span class="mini-titre">{t(x["court"])}</span>
          <span class="mini-meta">{duree(x["total"])} · {u("mini_age")}</span>
        </a></li>''')
    return '\n'.join(cartes)


def page_recette(r, toutes):
    url = r['paires'][L]
    img = f'{BASE}/assets/img/recettes/{r["photo"]}-1200.webp' if r['photo'] else None
    fil_html, fil_data = fil([(u('fil_accueil'), u('accueil')), (u('fil_recettes'), u('liste')), (r['court'], None)])
    recipe = {
        '@type': 'Recipe', '@id': f'{SITE}{url}#recette', 'name': ap(r['h1']), 'description': ap(r['description']),
        'author': {'@type': 'Organization', 'name': 'Popote Duo', 'url': f'{SITE}{BASE}'},
        'datePublished': PUBLIE if L == 'fr' else PUBLIE_EN, 'inLanguage': u('inLanguage'),
        'prepTime': r['prep'], 'cookTime': r['cook'], 'totalTime': r['total'],
        'recipeYield': ap(r['quantite']), 'recipeCategory': r['recipeCategory'], 'recipeCuisine': u('cuisine'),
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

    meta = zip(u('meta'), [r['duree'], r['quantite'], u('age_min'), r['allergenes']])
    meta_html = ''.join(f'<div><dt>{k}</dt><dd>{t(v)}</dd></div>' for k, v in meta)
    ingr = '\n'.join(f'          <li>{t(x)}</li>' for x in r['ingredients'])
    etapes = '\n'.join(etape(i, e) for i, e in enumerate(r['etapes'], 1))
    astuces = '\n'.join(f'        <li><b>{t(k)}</b>{u("sep") if not k.endswith("?") else " "}{t(v)}</li>' for k, v in r['astuces'])
    questions = '\n'.join(f'        <details><summary>{t(q)}</summary><p>{t(rep)}</p></details>' for q, rep in r['faq'])
    titre_app = r['app']['titre'] if r['app'] else None
    if titre_app:
        fin_titre, fin_texte = u('fin_titre'), u('fin_texte')(t(titre_app))
        barre_txt, barre_btn = u('barre')(t(titre_app)), u('essayer')
    else:
        fin_titre, fin_texte = u('fin_pas_titre'), u('fin_pas_texte')(t(r['court']))
        barre_txt, barre_btn = u('barre_pas'), u('voir')
    barre = f'''<div class="barre-app" id="barreApp" hidden>
  <p>{barre_txt}<span>{u("barre_fine")}</span></p>
  <a class="btn btn-ink btn-s" href="{app_url(r)}" data-app>{barre_btn}</a>
</div>'''

    corps = f'''{nav(r["paires"])}
<main id="contenu">
  <div class="wrap">
    {fil_html}
    <header class="r-tete">
      <div class="r-titre">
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
          <h2 id="ingr-titre">{u("ingredients")}</h2>
          <ul>
{ingr}
          </ul>
          <p class="ingr-appli">{u("ingr_appli")}</p>
        </section>
      {carte_app(r, "appHaut")}
      </aside>

      <div class="r-corps">
        <section class="duo" aria-labelledby="duo-titre">
          <h2 id="duo-titre">{u("duo_titre")}</h2>
          <p class="duo-regle">{u("duo_regle")}</p>
          <p class="duo-appli">{u("duo_appli")}</p>
          <ol class="r-etapes">
{etapes}
          </ol>
        </section>

        <section class="r-bloc" aria-labelledby="astuces-titre">
          <h2 id="astuces-titre">{u("astuces")}</h2>
          <ul class="astuces">
{astuces}
          </ul>
        </section>

        <section class="r-bloc faq-list" aria-labelledby="faq-titre">
          <h2 id="faq-titre">{u("faq")}</h2>
{questions}
        </section>

        <section class="r-bloc" aria-labelledby="badges-titre">
          <h2 id="badges-titre">{u("badges")}</h2>
          <p class="badges-txt">{u("badges_txt")}</p>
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
        <a class="btn btn-lime" href="{app_url(r)}" data-app>{u("cuisiner") if titre_app else u("voir_appli")}{arr()}</a>
        <p class="app-fine">{u("fin_fine")}</p>
      </div>
    </div>
  </section>

  <section class="wrap r-autres" aria-labelledby="autres-titre">
    <h2 id="autres-titre">{u("autres")}</h2>
    <ul class="minis">
{autres(r, toutes)}
    </ul>
    <a class="link" href="{u("liste")}">{u("toutes")}<svg><use href="#i-arrow"/></svg></a>
  </section>
</main>

'''
    return tete(r['title'], r['description'], url, img, r['alt'], donnees, r['paires']) + corps + pied(barre)


def page_liste(toutes):
    url = u('liste')
    paires = {'fr': UI['fr']['liste'], 'en': UI['en']['liste']}
    title, desc = u('l_title'), u('l_desc')
    fil_html, fil_data = fil([(u('fil_accueil'), u('accueil')), (u('fil_recettes'), None)])
    liste = {'@type': 'ItemList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': f'{SITE}{r["paires"][L]}', 'name': ap(r['h1'])}
        for i, r in enumerate(toutes)]}
    page = {'@type': 'CollectionPage', '@id': f'{SITE}{url}', 'url': f'{SITE}{url}', 'name': ap(title), 'description': ap(desc),
            'inLanguage': u('inLanguage'), 'isPartOf': {'@id': 'https://popoteduo.app/#site'}, 'mainEntity': liste}
    donnees = {'@context': 'https://schema.org', '@graph': [page, fil_data]}

    cartes = []
    for i, r in enumerate(toutes):
        n_enfant = sum(1 for e in r['etapes'] if e['role'] != 'adult')
        cartes.append(f'''      <li class="carte-r{" carte-une" if i == 0 else ""}"><a href="{r["paires"][L]}">
        {photo(r, 600, "carte-photo", lazy=i > 1, sizes="(min-width: 900px) 33vw, 100vw")}
        <span class="carte-corps">
          <span class="carte-cat">{t(r["categorie"])}</span>
          <span class="carte-titre">{t(r["h1"])}</span>
          <span class="carte-meta">{duree(r["total"])} · {u("l_meta")(n_enfant, len(r["etapes"]))}</span>
        </span>
      </a></li>''')
    cartes = '\n'.join(cartes)
    exemple = etape(2, toutes[0]['etapes'][1]).replace('id="etape-2"', 'id="exemple"')

    corps = f'''{nav(paires)}
<main id="contenu">
  <div class="wrap">
    {fil_html}
    <header class="l-tete">
      <h1 class="h1">{u("l_h1")}</h1>
      <p class="lead">{u("l_lead")}</p>
    </header>
    <ul class="cartes-r">
{cartes}
    </ul>
  </div>

  <section class="wrap l-duo" aria-labelledby="l-duo-titre">
    <div class="l-duo-txt">
      <p class="num">{u("l_num")}</p>
      <h2 class="h2" id="l-duo-titre">{u("l_h2")}</h2>
      <p class="lead">{u("l_duo")}</p>
      <a class="btn btn-ink" href="{APP}/recettes" data-app>{u("voir_appli")}{arr()}</a>
      <p class="app-fine">{u("l_fine")}</p>
    </div>
    <ol class="r-etapes r-exemple" aria-label="{a(u("l_exemple"))}">
{exemple}
    </ol>
  </section>
</main>

'''
    return tete(title, desc, url, None, None, donnees, paires) + corps + pied()


# L'accueil du domaine, ajouté au sitemap par POP-362 : à garder en tête quand le script le refait.
APPLI_SITEMAP = ('  <!-- L\'accueil du domaine : l\'appli, ouverte sans compte (POP-361, POP-362). Une seule langue, sans hreflang. -->\n'
                 f'  <url>\n    <loc>{SITE}/</loc>\n    <lastmod>2026-12-11</lastmod>\n  </url>\n')


def sitemap(toutes):
    def alt(paires):
        return (f'    <xhtml:link rel="alternate" hreflang="fr" href="{SITE}{paires["fr"]}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="en" href="{SITE}{paires["en"]}"/>\n'
                f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{paires["fr"]}"/>\n')

    def entree(loc, date, paires):
        return f'  <url>\n    <loc>{SITE}{loc}</loc>\n    <lastmod>{date}</lastmod>\n{alt(paires)}  </url>'

    accueil = {'fr': BASE, 'en': f'{BASE}/en'}
    listes = {'fr': UI['fr']['liste'], 'en': UI['en']['liste']}
    urls = [entree(BASE, PUBLIE, accueil), entree(f'{BASE}/en', PUBLIE_EN, accueil),
            entree(listes['fr'], PUBLIE, listes), entree(listes['en'], PUBLIE_EN, listes)]
    for r in toutes:
        urls.append(entree(r['paires']['fr'], PUBLIE, r['paires']))
        urls.append(entree(r['paires']['en'], PUBLIE_EN, r['paires']))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!-- Fabriqué par outils/recettes.py : l\'accueil, la page des recettes et une page par recette, en français et en anglais. -->\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + APPLI_SITEMAP + '\n'.join(urls) + '\n</urlset>\n')


TEXTES_EN = ['slug', 'court', 'h1', 'title', 'description', 'chapo', 'intro', 'alt', 'duree', 'quantite', 'categorie',
             'allergenes', 'keywords', 'ingredients', 'astuces', 'faq', 'gouts']


def en_anglais(r, en):
    """La recette anglaise : les textes de recipes-en.json, le reste (photo, temps, rôles, gestes, appli) du français."""
    x = dict(r)
    for cle in TEXTES_EN:
        x[cle] = en[cle]
    if len(en['etapes']) != len(r['etapes']) or len(en['astuces']) != len(r['astuces']) \
            or len(en['faq']) != len(r['faq']) or len(en['gouts']) != len(r['gouts']):
        raise SystemExit(f'{r["slug"]} : la traduction n’a pas le même nombre d’étapes, d’astuces, de questions ou de goûts')
    x['etapes'] = [{**e, 'titre': e_en['titre'], 'kid': e_en['kid'], 'adult': e_en['adult'],
                    **({'minuteur': e_en['minuteur']} if e.get('minuteur') else {})}
                   for e, e_en in zip(r['etapes'], en['etapes'])]
    return x


def ecrire(dossier, toutes):
    dossier.mkdir(parents=True, exist_ok=True)
    for vieux in dossier.glob('*.html'):
        vieux.unlink()
    for r in toutes:
        (dossier / f'{r["slug"]}.html').write_text(page_recette(r, toutes), encoding='utf-8')
    (dossier / 'index.html').write_text(page_liste(toutes), encoding='utf-8')


def main():
    global L
    francaises = json.loads((ROOT / 'outils' / 'recettes.json').read_text(encoding='utf-8'))['recettes']
    traductions = {x['fr']: x for x in json.loads((ROOT / 'outils' / 'recipes-en.json').read_text(encoding='utf-8'))['recipes']}
    manque = [r['slug'] for r in francaises if r['slug'] not in traductions]
    if manque:
        raise SystemExit(f'Pas de traduction anglaise pour : {", ".join(manque)}')
    anglaises = []
    for r in francaises:
        en = en_anglais(r, traductions[r['slug']])
        paires = {'fr': f'{UI["fr"]["liste"]}/{r["slug"]}', 'en': f'{UI["en"]["liste"]}/{en["slug"]}'}
        r['paires'] = en['paires'] = paires
        anglaises.append(en)
    for L, toutes in (('fr', francaises), ('en', anglaises)):
        ecrire(ROOT / UI[L]['dossier'], toutes)
    L = 'fr'
    (ROOT / 'sitemap.xml').write_text(sitemap(francaises), encoding='utf-8')
    print(f'{len(francaises)} recettes en français et en anglais, les deux pages des recettes et le sitemap sont à jour.')


if __name__ == '__main__':
    main()
