---
name: unity-integration
description: "Importer les objets dans Unity, ajouter collisions et prefabs."
---

Première fois : ouvrir `game/` avec Unity Hub. La scène `Assets/Scenes/Main.unity` est créée et glTFast importe les `.glb`.
`game asset import <nom>` place `Assets/Models/<nom>/<nom>.glb` ; Unity l'importe à son ouverture.
Créer un Prefab à partir du modèle pour les collisions et scripts.
2D : sprites dans `Assets/Sprites/<nom>/`, Texture Type = Sprite.
