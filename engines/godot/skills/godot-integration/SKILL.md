---
name: godot-integration
description: "Importer les objets dans Godot, ajouter collisions et scènes."
---

`game asset import <nom>` place `game/models/<nom>/<nom>.glb` et lance l'import.
Créer une scène héritée du `.glb` pour y ajouter collisions et scripts : ne pas modifier le `.glb`.
Collision simple : `StaticBody3D` + `BoxShape3D` à la taille de l'objet, origine à la base.
2D : sprites dans `game/sprites/<nom>/`, à assembler en `SpriteFrames` pour `AnimatedSprite2D`. Pixel art : filtre de texture sur Nearest.
Vérifier : `godot --headless --path game --quit`.
