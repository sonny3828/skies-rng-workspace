# Règles du projet Skies RNG

## Concept et direction visuelle
- L'élément principal du jeu est le tirage et la collection de **Skies** (ciels et ambiances célestes : `Sky`, `Atmosphere`, `Clouds`, réglages `Lighting`, effets post-processing, astres/meshes célestes et VFX d'ambiance dans le ciel).
- **Ancrage fixe des modèles 3D célestes (règle anti-glissement caméra) :** ne **JAMAIS** repositionner un astre, une planète, un astrolabe, un décor 3D céleste ou une aurore lointaine sur `CurrentCamera.CFrame.Position` à chaque frame (`RenderStepped`/`Heartbeat`) — sinon l'objet bouge et glisse dans le ciel dès que le joueur dézoome la caméra ou se déplace. Toujours placer les modèles 3D célestes à une **position monde fixe** (autour du centre de la map, à distance lointaine ~`220–320` studs avec échelle agrandie proportionnellement) et n'animer que leur rotation sur place. Réserver le suivi dynamique uniquement aux particules météo locales (pluie, cendres, poussières) en suivant `HumanoidRootPart.Position` plutôt que la caméra.
- **Petite aura joueur uniquement :** chaque Sky peut ajouter une **petite aura discrète** autour du joueur en accord avec le ciel équipé (légères particules, faible lueur ou petit effet subtil), mais **jamais** une aura géante ou envahissante style *Sol's RNG*. Le focus visuel reste toujours le ciel.
- Pour toute création d'UI, de bouton, d'icône ou d'image, appliquer systématiquement le skill `skies-art-direction` (esthétique dark fantasy sobre faite main, zéro look généré par IA).
- Pour toute construction ou modification de map dans Roblox Studio, appliquer systématiquement le skill `roblox-map-building` (échelle, hiérarchie `Workspace/Map`, compatibilité `Lighting`/Skies).

## HUD & Active Buffs Policy
- **Point d'affichage unique obligatoire (`ActiveBuffsHUD`) :** tout objet équipé et tout buff ou modificateur actif du jeu (Reliques, Talismans, buff d'Obby, futures Potions, événements célestes, passifs de Codex) **DOIT obligatoirement passer par le système unifié `ActiveBuffsHUD`** ancré en bas à droite de l'écran.
- **Contenu obligatoire de chaque entrée :**
  - Son visuel : mini `ViewportFrame` 3D (via `GearViewport`) pour un équipement, ou icône monochrome sobre dédiée (`UIIcons`) pour un buff temporaire/permanent.
  - La valeur exacte du buff directement lisible (`+30% Luck`, `-10% CD`, etc.) et le décompte restant en temps réel si le buff est temporaire.
  - Une infobulle propre au survol détaillant le nom complet, le slot ou la catégorie, les effets exacts et la durée restante.
- **Zéro indicateur isolé :** interdiction stricte de créer des badges, compteurs ou indicateurs de buffs isolés ou cachés ailleurs dans le HUD.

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
2. **Enregistrer le Sky dans `ReplicatedStorage/Shared/SkiesConfig`** (`Id`, `DisplayName` en anglais, `RarityLabel`, `Chance` au format `1 in X`, `AccentColor`, `Description` en anglais, `AssetFolderName`, `TitleStyle`, et `SkyProp` ou `ShowcaseFocus` si le ciel possède un modèle 3D / point d'intérêt céleste).
   - Cette seule entrée rend **automatiquement** le Sky droppable côté serveur (`RNGServer`), visible dans le **Sky Index** (`???` tant que non découvert, prévisualisable avec focus caméra automatique), testable dans le **panneau Admin**, et stylisé dans **`SkyTitleBanner`**.
   - **Focus caméra Index automatique :** `SkiesRNG_UI` lit par ordre de priorité : `entry.ShowcaseFocus` (`WorldPos`, `Direction`, `SunElevation`, ou `TargetFolder` + `TargetNames` pour un `Celeste` custom), puis `entry.SkyProp.WorldPos` / `Offset`, puis auto-détection du plus grand `BasePart` visible dans `Workspace/Ciel_<Id>`, puis direction soleil/lune. Ne jamais coder en dur un `Id` de Sky dans `SkiesRNG_UI`.
   - **Langue :** tout texte visible joueur (UI, noms, descriptions, prompts, tooltips) doit être rédigé en **anglais** (avec `AutoLocalize = true` par défaut pour la traduction automatique Roblox).
3. **Tester en Playtest** via le panneau `[ADMIN]` (`Force Next Roll (1x)` + `Sky Index` preview) pour vérifier le drop, le cadrage auto dans l'Index, le rendu du ciel, la petite aura et le bandeau de titre.

## Économie de tokens (Entrée + MCP)
- Appliquer le skill `caveman` par défaut sur toutes les tâches de code/debug (repasser en mode normal uniquement si demandé).
- Chercher d'abord le symbole ou mot-clé (`grep`) avant d'ouvrir un script, et ne lire que les lignes utiles.
- Faire des éditions ciblées (diff/patch) sans réécrire un script complet ni le réafficher dans le chat.
- MCP Roblox / Blender : ne jamais lister récursivement tout `Workspace`, `ReplicatedStorage` ou `StarterGui` (cibler le chemin exact), et se limiter à 1 seul `screen_capture` final par tâche.

### Politique stricte Tripo AI (Économie de crédits)
- **Interdit par défaut & MCP Tripo interdit :** N'appelle JAMAIS l'outil MCP Tripo (clé API vide) et n'utilise JAMAIS Tripo de ta propre initiative. Utilise toujours en priorité la modélisation Python dans Blender ou les bibliothèques gratuites (Poly Haven, Poly Pizza).
- **Déclencheur explicite obligatoire :** Utilise Tripo UNIQUEMENT si le prompt contient explicitement la mention « utilise Tripo » (et précise pour quel asset).
- **Script local Playwright obligatoire (zéro API payante) :** Quand l'utilisateur demande explicitement de générer un asset via Tripo, exécute `python tools/tripo_auto/tripo_web_gen.py --prompt "..." --name "..." --max-tris <budget>` (Texte → 3D) ou `python tools/tripo_auto/tripo_web_gen.py --image <chemin(s)> --name "..." --max-tris <budget>` (Image → 3D / Multi-View si plusieurs images dans `blender/references/` ou un chemin local accessible) — 1 seul essai max, jamais de retry automatique (`tools/tripo_auto/chrome_profile/` reste dans `.gitignore`). Utilise `python` (ou `py` si besoin) et la variable d'environnement optionnelle `BLENDER_PATH` si `blender.exe` n'est pas dans le PATH.
- **Prérequis locaux Tripo Web (par poste) :** `tools/tripo_auto/tripo_web_gen.py` nécessite une installation locale de Playwright (`python -m playwright install chromium`) et sa propre connexion `--login` (`tools/tripo_auto/chrome_profile/` n'est jamais partagé sur Git). Si Playwright ou la session locale n'est pas configurée sur le poste, l'IA doit se contenter de `tools/tripo_auto/clean_for_roblox.py`, des exports déjà présents dans `blender/exports/tripo_ready/` ou de la modélisation `bpy`.
- **Images collées uniquement dans le chat :** Si l'utilisateur demande « utilise Tripo » avec une image collée uniquement dans le chat sans chemin local accessible par Python, le prévenir immédiatement de sauvegarder l'image dans `blender/references/` au lieu de bricoler ou de lancer du Texte → 3D à la place.
- **1 essai max, zéro retry automatique :** Ne relance JAMAIS une seconde génération Tripo pour corriger un défaut. Corrige en local dans Blender ou attends le feu vert de l'utilisateur avant de consommer de nouveaux crédits.
- **Budgets de triangles adaptés (plafond Roblox ~20 000 tris par MeshPart) :**
  - Petit prop / décor : `1 500 – 4 000` tris (`--max-tris 4000`)
  - Asset hero (enclume, arme, relique) : `8 000 – 12 000` tris (`--max-tris 12000`)
  - Créature / dragon / boss : `12 000 – 18 000` tris (`--max-tris 18000`, et `<= 18 000` par MeshPart si multi-parties avec `--keep-parts`)
  - Accessoire avatar UGC rigide : `4 000` tris max
- **Sécurité anti-écrasement :** Si le mesh brut dépasse la cible de plus de `70 %` de réduction (ex. 500k–5M tris), ne fais PAS de `Decimate` direct : arrête et préviens l'utilisateur (ou bascule en workflow High-Poly → Low-Poly avec bake `DIFFUSE` Color uniquement + `NORMAL` tangente en `1024×1024`).
- **Usage ciblé :** Réserve Tripo uniquement aux formes complexes/organiques (statues, reliques sculptées, créatures, objets détaillés). Jamais pour des formes simples (piliers, arches, plateformes, VFX).