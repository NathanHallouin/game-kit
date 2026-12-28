---
name: textures
description: "Retoucher les textures avec Krita et la peinture de texture de Blender."
---

1. Ouvrir `textures/<nom>/<nom>_color.png` dans Krita, l'enregistrer en `<nom>_color.kra` au même endroit.
2. Dans Krita : couleurs, style, contraste. Les UV automatiques sont morcelés : les raccords se peignent plutôt dans Blender (Texture Paint).
3. `game asset textures <nom>` puis `game asset import <nom>`.

Après une peinture dans Blender, enregistrer l'image (Image > Save) : elle écrit le PNG, à reporter dans le `.kra` avant le prochain export Krita.
La carte de relief (`_normal.png`) est générée : ne pas la retoucher.
