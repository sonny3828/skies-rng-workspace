# Règles du projet Skies RNG

## Concept et direction visuelle
- L'élément principal du jeu est le tirage et la collection de **Skies** (ciels et ambiances célestes : `Sky`, `Atmosphere`, `Clouds`, réglages `Lighting`, effets post-processing, astres/meshes célestes et VFX d'ambiance dans le ciel).
- **Petite aura joueur uniquement :** chaque Sky peut ajouter une **petite aura discrète** autour du joueur en accord avec le ciel équipé (légères particules, faible lueur ou petit effet subtil), mais **jamais** une aura géante ou envahissante style *Sol's RNG*. Le focus visuel reste toujours le ciel.

## Architecture Roblox Studio
- `ReplicatedStorage/Skies/<NomSky>` : dossier isolé par Sky contenant :
  - Les assets et réglages du ciel (`Sky`, `Atmosphere`, `Clouds`, effets `Lighting` comme `BloomEffect`, `ColorCorrectionEffect`, `SunRaysEffect`, plus un module/attributs pour les propriétés de `Lighting`).
  - Les éventuels éléments célestes (meshes 3D d'astres, anneaux lointains, VFX d'ambiance dans le ciel).
  - Un sous-dossier `PlayerAura` pour la petite aura discrète associée au Sky (et `Animations` uniquement si ce Sky a une pose).
- `ReplicatedStorage/Shared` : modules de données (table des raretés, poids RNG, liste des Skies).
- `ServerScriptService/RNGCore` : logique de tirage RNG, inventaire et DataStore.
- `StarterPlayer/StarterPlayerScripts/ClientEffects` : transition et application locale du Sky/`Lighting`, petite aura joueur, caméra et cutscenes.

## Sécurité et collaboration Team Create
- Ne JAMAIS calculer un tirage RNG ou valider une rareté côté client : tout tirage s'exécute côté serveur.
- Ne jamais modifier un dossier `Skies/<NomSky>` ou un script sur lequel l'autre développeur travaille sans confirmation.
- Conserver les sources de textures générées (skyboxes, nuages, particules) dans `/vfx/` et les fichiers Blender dans `/blender/`.