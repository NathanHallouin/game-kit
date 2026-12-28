---
name: asset-cleanup
description: "Nettoyer une sortie Pixal3D dans Blender : allègement, échelle, UV, textures. À utiliser après game asset add."
---

`game asset clean <nom> --height <mètres>` (hauteur mémorisée pour les fois suivantes).

Le script fusionne les maillages, allège jusqu'au budget, refait les UV, reporte couleur et relief, pose l'origine à la base.

Ensuite, faire contrôler `blender/<nom>.blend` : trous, faces noires, coutures visibles, orientation (avant vers -Y). Retoucher à la main si besoin, puis enregistrer sous le même nom.
Budget trop bas (forme abîmée) : relancer avec `--triangles 10000`. Relancer `clean` écrase les retouches et demande `--force` : obtenir l'accord d'abord.
Les personnages à animer passent par le skill `characters`.
