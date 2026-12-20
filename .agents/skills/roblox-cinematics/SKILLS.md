---
name: roblox-cinematics
description: Conçoit et implémente des cinématiques de drop pour les Skies rares dans Roblox Studio (moteur de caméra scriptable, plans multiples, bandes noires letterbox, FOV punch, camera shake, synchro animations R15, Lighting et VFX). À utiliser pour toute création de cutscene ou de système de caméra cinématique.
---

# Standards de cinématiques (Skies RNG)

## Architecture obligatoire (Moteur + Modules par Sky)
Ne jamais coder des cinématiques en dur dans le script de roll ou l'UI principale.
1. **Moteur central :** `StarterPlayerScripts/ClientEffects/CutsceneController.luau`
   - Gère le cycle de vie complet : verrouillage propre du joueur, masquage du HUD, bandes noires, caméra `Scriptable`, bouton **Skip** discret, et **restauration garantie** (`pcall` + cleanup systématique) même en cas d'erreur, de Skip ou de mort du joueur.
   - Expose un objet contexte `ctx` passé à chaque cinématique :
     - `ctx:SetShot(cframe, fov)` — coupe franche (cut sec sur un nouveau plan).
     - `ctx:MoveCamera(targetCFrame, duration, easingStyle, easingDirection, targetFov)` — travellings, orbites, plongées/contre-plongées fluides.
     - `ctx:OrbitTarget(originPos, startAngle, endAngle, radius, height, duration, lookOffset)` — rotation cinématique autour du personnage ou vers le ciel.
     - `ctx:Shake(intensity, duration, frequency)` — tremblement amorti au bruit de Perlin **superposé** dans `RenderStepped` (jamais en conflit avec un Tween).
     - `ctx:SetLetterbox(enabled, duration)` — bandes noires cinématiques (`ScreenGui` avec `IgnoreGuiInset = true`, hauteur ~`0.11` en haut et en bas).
     - `ctx:Flash(color, startAlpha, duration)` / `ctx:ImpactFrame(duration)` — flash ou frame d'impact sobre (style Deepwoken / Sol's RNG, pas de strobo agressif).
     - `ctx:PlayCharacterAnim(animationId, priority)` — joue une animation R15 (`Action4`) en s'appuyant sur les règles de `roblox-r15-animation`.
     - `ctx:Wait(seconds)` — attente annulable instantanément si le joueur déclenche `Skip`.
2. **Cinématique dédiée par Sky rare :** `ReplicatedStorage/Skies/<NomSky>/Cutscene.luau`
   - Module autonome qui retourne `function(ctx, character, skyFolder)`.
   - Se déclenche automatiquement depuis le client si le Sky tiré dépasse un seuil de rareté (ex. `Chance >= 100`) ou possède un module `Cutscene`.

## Règles techniques caméra & sécurité client
- **Boucle unique `RenderStepped` (priorité `Enum.RenderPriority.Camera.Value + 1`) :** calculer `finalCFrame = baseCFrame * shakeOffset * swayOffset` à chaque frame. Ne jamais modifier `Camera.CFrame` directement via `TweenService` pendant qu'un shake tourne.
- **Bandes noires propres :** `ScreenGui.IgnoreGuiInset = true`, `ResetOnSpawn = false`, `DisplayOrder` au-dessus du HUD mais en dessous de l'écran de révélation finale si nécessaire.
- **Gestion du personnage :** ancrer proprement `HumanoidRootPart` (ou bloquer les inputs via `ContextActionService`) et sauvegarder son `CFrame`/état initial ; restaurer impérativement à la fin.
- **Nettoyage absolu à la fin (ou au Skip) :**
  - Restaurer `Camera.CameraType = Enum.CameraType.Custom`, `Camera.FieldOfView = 70`, `Camera.CameraSubject = humanoid`.
  - Stopper toutes les pistes d'animation de cutscene et détruire les effets temporaires / clones locaux.
  - Réafficher le HUD et enchaîner sur l'overlay de choix (`Equip / Store / Discard`).

## Mise en scène recommandée (rythme en 3 actes, 4 à 7 secondes max)
Pour un jeu RNG, une cinématique doit impressionner sans devenir pénible au bout de 50 rolls :
1. **Acte 1 — Tension (1.0 à 1.8 s) :** HUD disparaît, bandes noires se ferment, le monde s'assombrit légèrement (`ColorCorrection` / ambiance), plan serré ou travelling lent sur le personnage qui lève la tête, montée sonore + léger resserrement du FOV (`70` → `58`).
2. **Acte 2 — Révélation du Sky (1.5 à 3.0 s) :** cut sec ou *impact frame* bref, bascule spectaculaire vers le nouveau `Sky` + `Lighting` + VFX (`roblox-vfx`), contre-plongée large depuis le personnage vers le ciel (`FOV` punch vers `85` puis retour `72` + `Shake`), personnage dans sa pose climax (`Action4`), apparition en typo serif du **Nom du Sky** et de sa rareté **`1 in X`**.
3. **Acte 3 — Retour (0.5 à 0.8 s) :** ouverture des bandes noires, transition douce vers la caméra joueur, affichage des boutons d'action du roll.

## Vérification visuelle
- Tester la cinématique en boucle avec le panneau Admin (`Lock Roll`) pour vérifier le timing, le cadrage du ciel et l'absence de clipping caméra dans le sol ou les murs.
- Prendre des `screen_capture` à chaque acte (tension, climax, fin de cutscene) pour valider les plans et confirmer que la caméra revient bien en mode normal après la fin et après un Skip.