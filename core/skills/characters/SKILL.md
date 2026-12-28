---
name: characters
description: "Préparer un personnage animé : refaire le maillage, poser le squelette, animer. Travail manuel guidé."
---

Guide la personne pas à pas, une étape à la fois, sans prétendre le faire à sa place.
1. Générer le personnage en pose en A, bras écartés du corps.
2. `game asset clean <nom> --height 1.8 --triangles 10000`.
3. Vérifier la topologie aux articulations ; refaire le maillage à la main si elle plie mal.
4. Squelette avec l'extension Rigify, ou un service d'auto-rigging ; vérifier les poids.
5. Une Action Blender par animation (`idle`, `walk`...).
6. Ne plus relancer `clean` (il efface le squelette). Exporter avec `game asset import` ou `game asset sprites`.
