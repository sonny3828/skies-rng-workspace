---
name: roblox-map-building
description: Règles de level design, d'échelle, de performance et d'architecture pour construire et modifier la map de Skies RNG dans Roblox Studio sans casser le système de Skies.
---

# Roblox Map Building (Skies RNG)

## 1. Priorité au Ciel & Direction Artistique
- Appliquer `skies-art-direction` (dark fantasy sobre : `Basalt`, `Slate`, `Concrete`, `Limestone`, accents bronze mat `#B8A88A` en `Metal`, zéro néon fluo, zéro look plastique).
- **Ligne d'horizon dégagée :** garder le centre ouvert vers le ciel ; aucune structure haute ne doit obstruer la vue des Skies depuis le spawn.
- **Ne JAMAIS verrouiller ou écraser `Lighting` / `Sky` / `Atmosphere`** de manière rigide : la map doit rester compatible avec le changement dynamique de Skies (utiliser uniquement des matériaux neutres et des éclairages locaux subtils : braseros/lanternes chaleureux à faible portée).

## 2. Échelle Joueur & Gameplay (Studs)
- Avatar Roblox ≈ `5.5` studs de haut.
- **Marches d'escalier :** hauteur max `1.0` stud, profondeur min `1.5` stud (ou rampe invisible `CanCollide = true, Transparency = 1` par-dessus les marches décoratives).
- **Ponts / allées :** largeur min `12` studs ; portes/arches min `10` studs de large × `12` studs de haut.
- **Espacement :** prévoir des zones planes (`Plots`) bien délimitées et dégagées pour poser facilement de futurs bâtiments/PNJ.

## 3. Propreté Technique & Performance
- **Hiérarchie stricte :** tout ranger dans `Workspace/Map/` divisé en dossiers propres (`CorePlaza`, `Zones/CraftPlot`, `Zones/PotionPlot`, `Zones/ShrinePlot`, `Zones/DockPlot`, `Bridges`, `CloudBase`, `Decor`, `LightingProps`).
- **Zéro Z-fighting :** ne jamais superposer deux faces coplanaires au même Y/X/Z (décaler d'au moins `0.05` stud).
- **Ancrage & Collisions :** `Anchored = true` partout ; `CanCollide = false` et `CastShadow = false` sur les petits décors, nuages hors-sol, chaînes et brumes.
- **Anti-chute :** maintenir une limite basse (`VoidRescue`) qui ramène proprement le joueur au `SpawnLocation` si `Y < -60`.
- Regrouper les nuages dans `Workspace/Map/CloudBase` en modules propres pour pouvoir les remplacer facilement par des meshes Blender plus tard.