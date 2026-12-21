#!/usr/bin/env python3
"""
Automatisation locale Tripo Web Pro (Playwright) pour Skies RNG.

Usage:
  1) Connexion unique (sauvegarde la session dans tools/tripo_auto/chrome_profile/):
     python tools/tripo_auto/tripo_web_gen.py --login

  2) Génération Texte -> 3D (.glb -> blender/imports/<name>.glb):
     python tools/tripo_auto/tripo_web_gen.py --prompt "dark fantasy forged iron anvil" --name "forge_anvil" --max-tris 12000

  3) Génération Image -> 3D ou Multivue (.glb -> blender/imports/<name>.glb):
     python tools/tripo_auto/tripo_web_gen.py --image blender/references/dragon_front.png --name "dragon" --max-tris 18000
     python tools/tripo_auto/tripo_web_gen.py --image blender/references/front.png blender/references/back.png --name "dragon" --max-tris 18000
"""

from __future__ import annotations

import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Iterable

try:
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
    from playwright.sync_api import sync_playwright
except ImportError:
    print(
        "[ERREUR] Playwright n'est pas installé. Installe-le avec :\n"
        "  pip install playwright\n"
        "  playwright install chromium",
        file=sys.stderr,
    )
    sys.exit(1)

# =============================================================================
# SÉLECTEURS CENTRALISÉS (Modifier ici en 10s si Tripo change son UI)
# Chaque entrée accepte une liste de sélecteurs CSS ou Playwright testés dans l'ordre.
# =============================================================================
TRIPO_LOGIN_URL = "https://studio.tripo3d.ai/"
TRIPO_URL = "https://studio.tripo3d.ai/fr/workspace/generate"

SELECTORS: dict[str, list[str]] = {
    # Onglet/mode Image-to-3D (1er bouton icône image dans le switcher de mode)
    "image_tab": [
        "button:has-text('Image to 3D')",
        "button:has-text('Image vers 3D')",
        "div:has(> button:nth-child(4)):not(:has(> button:nth-child(5))) > button:nth-child(1)",
    ],
    # Onglet/mode Multi-View (2e bouton icône cube 3D dans le switcher de mode)
    "multiview_tab": [
        "button:has-text('Multi-View')",
        "button:has-text('Multi-view')",
        "button:has-text('Multivue')",
        "div:has(> button:nth-child(4)):not(:has(> button:nth-child(5))) > button:nth-child(2)",
    ],
    # Onglet/mode Text-to-3D (4e bouton icône crayon dans le switcher de mode, ou texte)
    "text_to_3d_tab": [
        "button:has-text('Text to 3D')",
        "button:has-text('Texte vers 3D')",
        "div:has(> button:nth-child(4)):not(:has(> button:nth-child(5))) > button:nth-child(4)",
    ],
    # Champ d'upload fichier image (Image-to-3D et Multi-View)
    "file_input": [
        "input[type='file'][accept*='image']",
        "input[type='file']",
    ],
    # Aperçu d'image chargée dans le panneau de gauche (vérification post-upload)
    "image_preview": [
        "img[src^='blob:']",
        "img[src^='data:image']",
        "img[alt*='preview' i]",
        "img[alt*='upload' i]",
    ],
    # Champ de saisie du prompt
    "prompt_input": [
        "textarea[placeholder*='Décrivez' i]",
        "textarea[placeholder*='Describe' i]",
        "textarea[placeholder*='prompt' i]",
        "textarea",
        "div[contenteditable='true']",
    ],
    # Bouton de lancement de la génération (évite 'Générer une image pour la 3D')
    "generate_button": [
        "button:has-text('Générer'):not(:has-text('image'))",
        "button:has-text('Generate'):not(:has-text('image'))",
        "button[type='submit']",
    ],
    # Indicateur de génération en cours (optionnel, sert à attendre la fin)
    "generating_indicator": [
        "text=/Génération|En cours|File d'attente|Generating|Queued|Processing|Drafting/i",
        "[data-testid='generating-progress']",
    ],
    # Bouton ouvrant le menu d'export / téléchargement du modèle généré
    "export_button": [
        "button:has-text('Exporter')",
        "button:has-text('Télécharger'):not(:has-text('modèle'))",
        "button:has-text('Export')",
        "button:has-text('Download')",
        "[aria-label*='Exporter' i]",
        "[aria-label*='Télécharger' i]",
        "[aria-label*='Export' i]",
        "[aria-label*='Download' i]",
    ],
    # Option format GLB dans le menu/modale d'export (optionnel si GLB par défaut)
    "format_glb_option": [
        "button:has-text('GLB')",
        "[role='menuitem']:has-text('GLB')",
        "[role='option']:has-text('GLB')",
        "label:has-text('GLB')",
        "text='GLB'",
    ],
    # Bouton final de confirmation de téléchargement dans la modale/popover d'export
    "confirm_download_button": [
        "button:has-text('Exporter') >> nth=1",
        "button:has-text('Export') >> nth=1",
        "[role='dialog'] button:has-text('Télécharger')",
        "[role='dialog'] button:has-text('Exporter')",
        "[role='dialog'] button:has-text('Download')",
        "[role='dialog'] button:has-text('Export')",
        "button:has-text('Download GLB')",
        "button:has-text('Télécharger')",
        "button:has-text('Download')",
    ],
}

# =============================================================================
# CHEMINS DU WORKSPACE
# =============================================================================
SCRIPT_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = SCRIPT_DIR.parent.parent
PROFILE_DIR = SCRIPT_DIR / "chrome_profile"
IMPORTS_DIR = WORKSPACE_ROOT / "blender" / "imports"
EXPORTS_DIR = WORKSPACE_ROOT / "blender" / "exports" / "tripo_ready"
CLEAN_SCRIPT = SCRIPT_DIR / "clean_for_roblox.py"


def log(step: str, msg: str) -> None:
    ts = time.strftime("%H:%M:%S")
    print(f"[{ts}] [{step}] {msg}", flush=True)


def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_\-]", "_", name.strip())
    return cleaned or "tripo_asset"


def find_first_visible(page, selectors: Iterable[str], timeout_ms: int = 3000):
    """Retourne (locator, selector) pour le premier sélecteur visible trouvé."""
    for sel in selectors:
        try:
            loc = page.locator(sel).first
            loc.wait_for(state="visible", timeout=timeout_ms)
            return loc, sel
        except PlaywrightTimeoutError:
            continue
        except Exception:
            continue
    return None, None


def launch_context(playwright):
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    log("BROWSER", f"Ouverture Chromium avec profil persistant : {PROFILE_DIR}")
    return playwright.chromium.launch_persistent_context(
        user_data_dir=str(PROFILE_DIR),
        headless=False,
        accept_downloads=True,
        viewport={"width": 1440, "height": 900},
        args=[
            "--disable-blink-features=AutomationControlled",
        ],
    )


def run_login_mode() -> int:
    with sync_playwright() as p:
        context = launch_context(p)
        page = context.pages[0] if context.pages else context.new_page()
        log("LOGIN", f"Navigation vers {TRIPO_LOGIN_URL}")
        page.goto(TRIPO_LOGIN_URL, wait_until="domcontentloaded", timeout=60000)
        log(
            "LOGIN",
            "Connecte-toi à ton compte Tripo Pro dans la fenêtre ouverte, "
            "puis FERME la fenêtre du navigateur pour sauvegarder la session.",
        )
        try:
            while len(context.pages) > 0:
                time.sleep(0.5)
        except KeyboardInterrupt:
            log("LOGIN", "Interruption manuelle, fermeture du contexte...")
        finally:
            try:
                context.close()
            except Exception:
                pass
    log("LOGIN", "Session sauvegardée dans chrome_profile/.")
    return 0


def find_blender_executable(explicit_path: str | None = None) -> str | None:
    if explicit_path and Path(explicit_path).is_file():
        return explicit_path
    env_blender = os.environ.get("BLENDER_PATH")
    if env_blender and Path(env_blender).is_file():
        return env_blender
    found = shutil.which("blender")
    if found:
        return found
    # Recherche standard Windows
    candidates = sorted(
        glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"),
        reverse=True,
    )
    return candidates[0] if candidates else None


def run_blender_cleanup(
    glb_path: Path,
    asset_name: str,
    blender_exe: str | None,
    max_tris: int,
    keep_parts: bool,
) -> int:
    if not CLEAN_SCRIPT.is_file():
        log("BLENDER", f"Script optionnel absent ({CLEAN_SCRIPT}), nettoyage ignoré.")
        return 0

    exe = find_blender_executable(blender_exe)
    if not exe:
        log(
            "BLENDER",
            "Blender introuvable dans PATH ou Program Files. Passe --blender-exe <chemin>.",
        )
        return 1

    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    fbx_out = EXPORTS_DIR / f"{asset_name}_roblox.fbx"
    cmd = [
        exe,
        "--background",
        "--python",
        str(CLEAN_SCRIPT),
        "--",
        str(glb_path),
        str(fbx_out),
        "--max-tris",
        str(max_tris),
    ]
    if keep_parts:
        cmd.append("--keep-parts")

    log(
        "BLENDER",
        f"Nettoyage Roblox en arrière-plan (max_tris={max_tris}, keep_parts={keep_parts}) -> {fbx_out}",
    )
    res = subprocess.run(cmd, check=False)
    if res.returncode == 0:
        log("BLENDER", f"Export Roblox prêt : {fbx_out}")
    elif res.returncode == 10:
        log(
            "BLENDER",
            "STOP ANTI-ÉCRASEMENT : réduction > 70% détectée. "
            "Bascule en workflow High-Poly -> Low-Poly + bake DIFFUSE/NORMAL 1024x1024.",
        )
    else:
        log("BLENDER", f"Échec du script Blender (code {res.returncode}).")
    return res.returncode


def find_first_attached(page, selectors: Iterable[str], timeout_ms: int = 5000):
    """Retourne (locator, selector) pour le premier sélecteur présent dans le DOM (même masqué, ex: input[type=file])."""
    for sel in selectors:
        try:
            loc = page.locator(sel)
            loc.first.wait_for(state="attached", timeout=timeout_ms)
            return loc, sel
        except PlaywrightTimeoutError:
            continue
        except Exception:
            continue
    return None, None


def upload_reference_images(page, image_paths: list[Path]) -> bool:
    """Sélectionne Image-to-3D ou Multi-View, uploade les images et vérifie l'aperçu."""
    is_multiview = len(image_paths) > 1
    tab_key = "multiview_tab" if is_multiview else "image_tab"
    mode_label = "Multi-View" if is_multiview else "Image-to-3D"

    tab_loc, tab_sel = find_first_visible(page, SELECTORS[tab_key], timeout_ms=4000)
    if tab_loc:
        log("IMAGE", f"Sélection mode {mode_label} ({tab_sel})...")
        tab_loc.click()
        page.wait_for_timeout(1200)
    else:
        log("IMAGE", f"Onglet {mode_label} non détecté (peut-être déjà actif), poursuite...")

    file_loc, file_sel = find_first_attached(page, SELECTORS["file_input"], timeout_ms=8000)
    if not file_loc:
        log(
            "ERREUR",
            "Champ input[type='file'] introuvable. Vérifie la connexion (--login) "
            "ou ajuste SELECTORS['file_input'].",
        )
        return False

    count = file_loc.count()
    log("IMAGE", f"Trouvé {count} champ(s) file ({file_sel}). Upload de {len(image_paths)} image(s)...")

    if is_multiview:
        if count >= len(image_paths):
            for idx, img_path in enumerate(image_paths):
                log("IMAGE", f"  Slot {idx + 1}/{len(image_paths)} <- {img_path.name}")
                file_loc.nth(idx).set_input_files(str(img_path))
                page.wait_for_timeout(600)
        else:
            log("IMAGE", f"  Upload groupé de {len(image_paths)} image(s) sur le champ unique...")
            file_loc.first.set_input_files([str(p) for p in image_paths])
    else:
        log("IMAGE", f"  Upload <- {image_paths[0].name}")
        file_loc.first.set_input_files(str(image_paths[0]))

    # Vérification du chargement de l'aperçu (blob:/data:image dans le panneau gauche)
    page.wait_for_timeout(1500)
    prev_loc, prev_sel = find_first_visible(page, SELECTORS["image_preview"], timeout_ms=10000)
    if prev_loc:
        log("IMAGE", f"Aperçu image chargé et visible ({prev_sel}).")
        return True

    # Fallback : vérifier qu'au moins une <img> chargée est présente dans le panneau gauche (x < 400)
    has_left_img = page.evaluate(
        """() => {
            return [...document.querySelectorAll('img')].some(img => {
                const r = img.getBoundingClientRect();
                return r.x < 420 && r.width > 40 && r.height > 40 && img.complete && img.naturalWidth > 0;
            });
        }"""
    )
    if has_left_img:
        log("IMAGE", "Aperçu image détecté dans le panneau gauche.")
        return True

    log(
        "ERREUR",
        "Impossible de confirmer le chargement de l'aperçu image après upload. "
        "Ajuste SELECTORS['file_input'] ou SELECTORS['image_preview'].",
    )
    return False


def run_generate_mode(
    prompt: str | None,
    images: list[Path],
    name: str,
    timeout_s: int,
    blender_exe: str | None,
    no_clean: bool,
    max_tris: int,
    keep_parts: bool,
) -> int:
    asset_name = sanitize_filename(name)
    IMPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_glb = IMPORTS_DIR / f"{asset_name}.glb"

    for img_path in images:
        if not img_path.is_file():
            log("ERREUR", f"Image introuvable : {img_path}")
            return 1

    with sync_playwright() as p:
        context = launch_context(p)
        page = context.pages[0] if context.pages else context.new_page()

        try:
            log("NAV", f"Ouverture de {TRIPO_URL}")
            page.goto(TRIPO_URL, wait_until="domcontentloaded", timeout=60000)
            log("NAV", "Attente du chargement de l'espace de travail 3D...")
            try:
                page.wait_for_selector("button:has-text('Générer'), button:has-text('Generate')", timeout=30000)
            except PlaywrightTimeoutError:
                pass
            page.wait_for_timeout(2000)

            if images:
                # Mode Image-to-3D ou Multi-View
                if not upload_reference_images(page, images):
                    return 2
                # Optionnel : remplir un prompt complémentaire si fourni et visible
                if prompt:
                    prompt_loc, prompt_sel = find_first_visible(
                        page, SELECTORS["prompt_input"], timeout_ms=2000
                    )
                    if prompt_loc:
                        log("PROMPT", f"Prompt complémentaire saisi ({prompt_sel})...")
                        prompt_loc.click()
                        prompt_loc.fill(prompt)
            else:
                # Mode Text-to-3D
                tab_loc, tab_sel = find_first_visible(
                    page, SELECTORS["text_to_3d_tab"], timeout_ms=3000
                )
                if tab_loc:
                    log("UI", f"Onglet Text-to-3D détecté ({tab_sel}), clic...")
                    tab_loc.click()
                    page.wait_for_timeout(1000)

                log("PROMPT", "Recherche du champ prompt...")
                prompt_loc, prompt_sel = find_first_visible(
                    page, SELECTORS["prompt_input"], timeout_ms=10000
                )
                if not prompt_loc:
                    log(
                        "ERREUR",
                        "Champ prompt introuvable. Vérifie que tu es connecté (--login) "
                        "ou ajuste SELECTORS['prompt_input'].",
                    )
                    return 2

                log("PROMPT", f"Champ trouvé ({prompt_sel}). Saisie du prompt...")
                prompt_loc.click()
                prompt_loc.fill(prompt or "")

            # 2. Bouton Generate
            log("GENERATE", "Recherche du bouton de génération...")
            gen_loc, gen_sel = find_first_visible(
                page, SELECTORS["generate_button"], timeout_ms=5000
            )
            if not gen_loc:
                log(
                    "ERREUR",
                    "Bouton Generate introuvable. Ajuste SELECTORS['generate_button'].",
                )
                return 3

            log("GENERATE", f"Clic sur {gen_sel} (1 seul essai, zéro retry).")
            gen_loc.click()

            # 3. Attente de la fin de génération
            log("WAIT", f"Attente de la génération (timeout max {timeout_s}s)...")
            deadline = time.monotonic() + timeout_s
            export_loc = None
            export_sel = None

            # Petite pause initiale pour laisser l'état "generating" apparaître
            page.wait_for_timeout(4000)

            while time.monotonic() < deadline:
                # Vérifie si un indicateur de génération est encore actif
                gen_active, _ = find_first_visible(
                    page, SELECTORS["generating_indicator"], timeout_ms=1000
                )
                if not gen_active:
                    export_loc, export_sel = find_first_visible(
                        page, SELECTORS["export_button"], timeout_ms=1500
                    )
                    if export_loc and export_loc.is_enabled():
                        log("WAIT", f"Génération terminée ! Bouton prêt ({export_sel}).")
                        break
                remaining = int(deadline - time.monotonic())
                log("WAIT", f"En cours... ({max(remaining, 0)}s restantes)")
                page.wait_for_timeout(5000)

            if not export_loc:
                log(
                    "ERREUR",
                    f"Timeout ({timeout_s}s) atteint sans trouver le bouton Export/Download. "
                    "Ajuste SELECTORS['export_button'] ou vérifie la fenêtre.",
                )
                return 4

            # 4. Téléchargement .glb
            log("DOWNLOAD", f"Déclenchement de l'export via {export_sel}...")
            download = None

            # Cas A : le clic sur export_button lance directement le téléchargement
            try:
                with page.expect_download(timeout=8000) as dl_info:
                    export_loc.click()
                download = dl_info.value
            except PlaywrightTimeoutError:
                # Cas B : le clic a ouvert une modale / un menu d'export
                log("DOWNLOAD", "Menu/modale d'export détecté, sélection du format GLB...")
                glb_loc, glb_sel = find_first_visible(
                    page, SELECTORS["format_glb_option"], timeout_ms=3000
                )
                if glb_loc:
                    log("DOWNLOAD", f"Option GLB trouvée ({glb_sel}), clic...")
                    try:
                        with page.expect_download(timeout=5000) as dl_info:
                            glb_loc.click()
                        download = dl_info.value
                    except PlaywrightTimeoutError:
                        pass

                if download is None:
                    confirm_loc, confirm_sel = find_first_visible(
                        page, SELECTORS["confirm_download_button"], timeout_ms=5000
                    )
                    if not confirm_loc:
                        log(
                            "ERREUR",
                            "Bouton de confirmation Download introuvable. "
                            "Ajuste SELECTORS['confirm_download_button'].",
                        )
                        return 5
                    log("DOWNLOAD", f"Clic final sur {confirm_sel}...")
                    with page.expect_download(timeout=60000) as dl_info:
                        confirm_loc.click()
                    download = dl_info.value

            download.save_as(str(out_glb))
            log("DONE", f"Fichier sauvegardé : {out_glb}")

        finally:
            context.close()

    # 5. Option bonus : nettoyage automatique Blender
    if not no_clean:
        return run_blender_cleanup(
            out_glb, asset_name, blender_exe, max_tris=max_tris, keep_parts=keep_parts
        )

    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Génération 3D locale via Tripo Web Pro (Playwright)."
    )
    parser.add_argument(
        "--login",
        action="store_true",
        help="Ouvre Tripo Studio pour sauvegarder la session dans chrome_profile/.",
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default=None,
        help="Prompt texte en anglais décrivant l'objet 3D (optionnel si --image est fourni).",
    )
    parser.add_argument(
        "--image",
        type=str,
        nargs="+",
        default=None,
        help="Un ou plusieurs chemins locaux d'images (1 = Image-to-3D, 2+ = Multi-View).",
    )
    parser.add_argument(
        "--name",
        type=str,
        help="Nom du fichier de sortie (sans extension), sauvegardé dans blender/imports/<name>.glb.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=240,
        help="Timeout d'attente de génération en secondes (défaut: 240).",
    )
    parser.add_argument(
        "--blender-exe",
        type=str,
        default=None,
        help="Chemin explicite vers blender.exe pour le nettoyage automatique.",
    )
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="Désactive l'appel automatique à tools/tripo_auto/clean_for_roblox.py.",
    )
    parser.add_argument(
        "--max-tris",
        type=int,
        default=12000,
        help="Budget max de triangles par MeshPart transmis à clean_for_roblox.py (défaut: 12000).",
    )
    parser.add_argument(
        "--keep-parts",
        action="store_true",
        help="Transmet --keep-parts à clean_for_roblox.py (export multi-objets sans join).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.login:
        return run_login_mode()

    if not args.name or (not args.prompt and not args.image):
        print(
            "[ERREUR] Utilise soit --login, soit --name \"...\" avec --prompt \"...\" et/ou --image <chemin(s)>.",
            file=sys.stderr,
        )
        return 1

    image_paths = [Path(p).resolve() for p in (args.image or [])]
    return run_generate_mode(
        prompt=args.prompt,
        images=image_paths,
        name=args.name,
        timeout_s=args.timeout,
        blender_exe=args.blender_exe,
        no_clean=args.no_clean,
        max_tris=args.max_tris,
        keep_parts=args.keep_parts,
    )


if __name__ == "__main__":
    sys.exit(main())
