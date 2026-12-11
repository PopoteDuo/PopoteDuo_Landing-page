# Recadre chaque photo de recette en 16:9, 4:3 et 1:1 pour les données structurées (POP-375).
#
# Google recommande, pour une recette, plusieurs images en 16:9, 4:3 et 1:1, chacune d'au moins
# 50 000 pixels : https://developers.google.com/search/docs/appearance/structured-data/recipe
# Les pages, elles, gardent la photo 3:2 (-1200 et -600) : ces recadrages ne servent qu'à Google.
#
# Part de assets/img/recettes/<photo>-1200.webp (1200×800) et écrit, à côté, un recadrage centré :
#     <photo>-16x9.webp   1200×675
#     <photo>-4x3.webp    1067×800
#     <photo>-1x1.webp     800×800
#
# À relancer quand une photo de recette change, puis relancer outils/recettes.py :
#     python3 outils/recadrer-photos.py
# Il faut Pillow (pip install pillow). Le site, lui, n'en dépend pas : les recadrages sont livrés.
import pathlib

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOSSIER = ROOT / 'assets/img/recettes'
FORMATS = {'16x9': (16, 9), '4x3': (4, 3), '1x1': (1, 1)}
QUALITE = 80


def recadrer(image, ratio):
    largeur, hauteur = image.size
    rw, rh = ratio
    if largeur * rh > hauteur * rw:  # trop large : on garde toute la hauteur
        cible = (round(hauteur * rw / rh), hauteur)
    else:  # trop haute : on garde toute la largeur
        cible = (largeur, round(largeur * rh / rw))
    gauche = (largeur - cible[0]) // 2
    haut = (hauteur - cible[1]) // 2
    return image.crop((gauche, haut, gauche + cible[0], haut + cible[1]))


def main():
    sources = sorted(DOSSIER.glob('*-1200.webp'))
    if not sources:
        raise SystemExit(f'Aucune photo dans {DOSSIER}')
    for source in sources:
        nom = source.name.removesuffix('-1200.webp')
        with Image.open(source) as image:
            image = image.convert('RGB')
            for suffixe, ratio in FORMATS.items():
                sortie = recadrer(image, ratio)
                assert sortie.width * sortie.height >= 50_000
                sortie.save(DOSSIER / f'{nom}-{suffixe}.webp', 'WEBP', quality=QUALITE, method=6)
        print(nom)


if __name__ == '__main__':
    main()
