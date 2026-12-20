# Règles du projet Skies RNG

## Concept et direction visuelle
- L'élément principal du jeu est le tirage et la collection de **Skies** (ciels et ambiances célestes : `Sky`, `Atmosphere`, `Clouds`, réglages `Lighting`, effets post-processing, astres/meshes célestes et VFX d'ambiance dans le ciel).
- **Petite aura joueur uniquement :** chaque Sky peut ajouter une **petite aura discrète** autour du joueur en accord avec le ciel équipé (légères particules, faible lueur ou petit effet subtil), mais **jamais** une aura géante ou envahissante style *Sol's RNG*. Le focus visuel reste toujours le ciel.
- Pour toute création d'UI, de bouton, d'icône ou d'image, appliquer systématiquement le skill `skies-art-direction` (esthétique dark fantasy sobre faite main, zéro look généré par IA).
- Pour toute construction ou modification de map dans Roblox Studio, appliquer systématiquement le skill `roblox-map-building` (échelle, hiérarchie `Workspace/Map`, compatibilité `Lighting`/Skies).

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

## Ajout d'un nouveau Sky (Checklist obligatoire)
`ReplicatedStorage/Shared/SkiesConfig` est la **source de vérité unique** pour les tirages RNG, l'Index des Skies, le bandeau de titre et le panneau Admin. À chaque création d'un nouveau Sky :
1. **Créer le dossier d'assets** `ReplicatedStorage/Skies/<Id>` avec ses réglages (`Sky`, `Atmosphere`, `Clouds`, post-processing, attributs `Lighting_*` et `Rarete`, module `Celeste` optionnel et sous-dossier `PlayerAura` discret).
2. **Enregistrer le Sky dans `ReplicatedStorage/Shared/SkiesConfig`** (`Id`, `DisplayName`, `RarityLabel`, `Chance` au format `1 in X`, `AccentColor`, `Description`, `AssetFolderName`, `TitleStyle`).
   - Cette seule entrée rend **automatiquement** le Sky droppable côté serveur (`RNGServer`), visible dans le **Sky Index** (`???` tant que non découvert, prévisualisable une fois débloqué), testable dans le **panneau Admin**, et stylisé dans **`SkyTitleBanner`**.
3. **Tester en Playtest** via le panneau `[ADMIN]` (`Force Next Roll (1x)` + `Sky Index` preview) pour vérifier le drop, le rendu du ciel, la petite aura et le bandeau de titre.

## Économie de tokens (Entrée + MCP)
- Appliquer le skill `caveman` par défaut sur toutes les tâches de code/debug (repasser en mode normal uniquement si demandé).
- Chercher d'abord le symbole ou mot-clé (`grep`) avant d'ouvrir un script, et ne lire que les lignes utiles.
- Faire des éditions ciblées (diff/patch) sans réécrire un script complet ni le réafficher dans le chat.
- MCP Roblox / Blender : ne jamais lister récursivement tout `Workspace`, `ReplicatedStorage` ou `StarterGui` (cibler le chemin exact), et se limiter à 1 seul `screen_capture` final par tâche.