---
name: sprites-2d
description: "Produire des sprites pour un jeu 2D : rendus depuis Blender ou dessinés dans Krita."
---

Depuis la 3D : `game asset sprites <nom> --directions 8` rend `idle` et chaque animation présente dans le `.blend`, en `<animation>_<direction>_<image>.png` sur fond transparent, dans le dossier de sprites du moteur.
`--directions 1` pour un jeu vu de côté (tourner l'objet dans Blender pour le mettre de profil).

Dessiné à la main : travailler en `.kra` dans `textures/<nom>/`, exporter avec `game asset textures <nom>`, copier les PNG dans le projet du moteur.
