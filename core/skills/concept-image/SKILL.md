---
name: concept-image
description: "Préparer une image de départ et générer un modèle 3D avec Pixal3D. À utiliser pour tout nouvel objet."
---

1. Image : un seul objet, entier, centré, fond uni, vue de trois quarts, sans ombre portée ni texte. La ranger dans `concepts/`.
2. Générer sur https://huggingface.co/spaces/TencentARC/Pixal3D (étape manuelle : demande à la personne de la faire et de télécharger le `.glb`). La démo a une file d'attente et peut être en veille.
3. `game asset add <chemin.glb> --name <nom>`.

Ne génère rien à partir d'un personnage ou d'une œuvre appartenant à quelqu'un d'autre. Avant de vendre le jeu, vérifier les licences de Pixal3D et de DINOv3.
