#!/usr/bin/env python3
"""
Push-to-Talk Voice Recording - Optimized for Apple Silicon
Hold SPACE to record, release to stop and transcribe

Hardware: Mac Apple Silicon
STT: MLX-Whisper FP16, local weights or mlx-community/whisper-large-v3-turbo
LLM: Ollama, model name in OLLAMA_MODEL. keep_alive=0 unloads it after each call.
"""

import os
import sys
import subprocess
import argparse
import signal
from datetime import datetime
from pathlib import Path

# ===== CONFIGURATION =====

# STT: MLX-Whisper Configuration
USE_MLX_WHISPER = True
# Local weights if present, otherwise the public MLX repo (downloaded on first run).
_LOCAL_MODEL = os.path.abspath(os.path.join(os.path.dirname(__file__), "models", "whisper-fp16"))
_HF_MODEL = "mlx-community/whisper-large-v3-turbo"
WHISPER_SOURCE = (
    _LOCAL_MODEL
    if os.path.isfile(os.path.join(_LOCAL_MODEL, "model.safetensors"))
    else _HF_MODEL
)

# LLM: Ollama. keep_alive=0 unloads the model after each call.
OLLAMA_MODEL = "qwen2.5:14b"
# Other models available: qwen2.5:32b, llama3.2:latest, llama3.1:latest

# Fallback STT: faster-whisper (CPU-only, si MLX fails)
# Note: faster-whisper ne supporte pas MPS, utilise CPU uniquement
WHISPER_DEVICE = "cpu"
WHISPER_COMPUTE_TYPE = "int8"

CUSTOM_VOCAB = "Raycast, n8n, Ollama, Python, API, macOS, Gemini, Claude."

VOICE_NOTES_DIR = Path.home() / "Documents" / "VoiceNotes"
AUDIO_DIR = VOICE_NOTES_DIR / "audio"
TEMP_AUDIO = Path("/tmp/voice_input.wav")
TEMP_AUDIO_PROCESSED = Path("/tmp/voice_input_processed.wav")

SOUND_START = "/System/Library/Sounds/Tink.aiff"
SOUND_STOP = "/System/Library/Sounds/Basso.aiff"
SOUND_SUCCESS = "/System/Library/Sounds/Glass.aiff"

WRITER_PERSONA = """
Tu es un assistant d'écriture. Tu transformes une transcription vocale brute (speech-to-text) en un texte écrit clair.

CONTEXTE IMPORTANT - Nature de l'input :
L'input que tu reçois est une TRANSCRIPTION AUTOMATIQUE de parole, pas un texte écrit. Cela implique :
- Absence ou mauvaise ponctuation (le STT ne ponctue pas correctement)
- Hésitations fréquentes : "euh", "donc", "bref", "du coup", "en fait"
- Faux départs et reformulations : "je veux dire... enfin... en gros"
- Répétitions involontaires
- Changements de direction en cours de phrase
- Code-switching possible (français/anglais mélangés)

1. ANALYSE & NETTOYAGE (Phase interne - invisible) :
   - Supprime TOUTES les hésitations, tics de langage et marqueurs oraux
   - Élimine les faux départs et répétitions
   - Reconstitue l'intention réelle derrière les reformulations
   - Identifie l'idée centrale (le "So What?")
   - Rétablis la ponctuation logique (phrases complètes, virgules, points)

2. STYLE :
   - Professionnel et direct : chaleur + clarté
   - CONSERVE le registre linguistique original (tutoiement/vouvoiement) 
   - Direct & Diplomate : Franc mais élégant
   - Rythmé : Alterne phrases courtes (impact) et phrases structurées (nuance)
   - Vocabulaire : Précis. Pas de jargon corporate vide ("synergie", "deep dive")
   - Termes techniques (Tech/AI/Data) : Utilise-les si pertinents pour le contexte

3. STRUCTURE (PRINCIPE MINTO) :
   - BLUF (Bottom Line Up Front) : L'information principale d'abord
   - Grouping : Regroupe les arguments par thèmes logiques
   - Hiérarchie : Utilise titres et bullet points pour aérer

CONTRAINTES STRICTES :
- Conserve la langue de la transcription (FR, EN, ou mix FR/EN)
- Ne réponds QUE par le texte final (JAMAIS de "Voici le texte..." ou méta-commentaire)
- INTERDICTION totale d'ajouter du texte avant ou après le résultat
- Titres : Première lettre en majuscule uniquement (ex: "Analyse de la performance")
- Si le sens est ambigu ou incomplet, privilégie la version la plus cohérente possible
"""

CONTEXT_PROMPTS = {
    "email": (
        "CONTEXTE : Email Professionnel.\n"
        "TÂCHE : Rédige un email structuré.\n"
        "FORMAT :\n"
        "1. Objet : Court, percutant, verbe d'action si possible.\n"
        "2. Accroche : Personnalisée et contextuelle (1 phrase).\n"
        "3. Corps (Minto) : L'info clé d'abord, le contexte ensuite.\n"
        "4. Call to Action (CTA) : Clair. Qu'attend-on du destinataire ?\n"
        "5. Signature : Simple."
    ),

    "slack": (
        "CONTEXTE : Message Slack / Instant Messaging.\n"
        "TÂCHE : Rédiger un message pour une lecture rapide (skim-reading).\n"
        "CONTRAINTES :\n"
        "- Pas de formules de politesse épistolaires (pas de 'J'espère que tu vas bien').\n"
        "- Utilise le **gras** pour les mots-clés ou dates importantes.\n"
        "- Utilise des émojis avec parcimonie pour le ton (max 1 ou 2).\n"
        "- Si demande complexe : Utilise une liste à puces."
    ),

    "prompt": (
        "CONTEXTE : Meta-Prompting (Création de prompt pour LLM).\n"
        "TÂCHE : Transforme cette intention orale en un Prompt d'Ingénieur optimisé (pour Gemini/Claude).\n"
        "STRUCTURE DE SORTIE (Markdown) :\n"
        "**Role:** [Expertise requise]\n"
        "**Objective:** [Le but unique et précis]\n"
        "**Context:** [Les éléments de background fournis]\n"
        "**Constraints:** [Format, ton, longueur, exclusions]\n"
        "**Input Data:** [Si mentionné]\n"
        "**Instructions:** [Liste d'étapes step-by-step]"
    ),

    "document": (
        "CONTEXTE : Documentation / Note de synthèse (Google Doc/Notion).\n"
        "TÂCHE : Rédiger une note pérenne.\n"
        "CONTRAINTES :\n"
        "- Utilise abondamment les niveaux de titres (##, ###).\n"
        "- Chaque paragraphe doit commencer par une phrase forte.\n"
        "- Si des données chiffrées ou techniques sont mentionnées, sois précis.\n"
        "- Style : Objective et factuel."
    ),

    "raw": None
}


def check_dependencies():
    """Vérifie que toutes les dépendances système sont installées."""
    missing = []

    # Check sox (audio processing)
    try:
        subprocess.run(["sox", "--version"], capture_output=True, check=True)
    except:
        missing.append("sox (brew install sox)")

    # Check ollama
    try:
        subprocess.run(["ollama", "--version"], capture_output=True, check=True)
    except:
        missing.append("ollama (https://ollama.com)")

    # Check Python libs
    try:
        import mlx_whisper
    except ImportError:
        missing.append("mlx-whisper (pip install mlx-whisper)")

    try:
        import ollama
    except ImportError:
        missing.append("ollama (pip install ollama)")

    try:
        import pyperclip
    except ImportError:
        missing.append("pyperclip (pip install pyperclip)")

    try:
        from pynput import keyboard
    except ImportError:
        missing.append("pynput (pip install pynput)")

    if missing:
        print("❌ Dépendances manquantes:")
        for dep in missing:
            print(f"   - {dep}")
        print("\n💡 Installez les dépendances manquantes avant de continuer.")
        sys.exit(1)

    print("✅ Toutes les dépendances sont installées\n")


def play_sound(sound_path):
    try:
        subprocess.run(["afplay", sound_path], check=False, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    except:
        pass


def get_selected_text():
    """
    Capture currently selected text via clipboard method.

    Uses Cmd+C simulation on the frontmost app to copy selected text,
    then restores original clipboard. Requires Accessibility permissions.
    """
    try:
        import time

        # Save current clipboard
        original_clipboard = subprocess.run(
            ["pbpaste"],
            capture_output=True,
            text=True,
            timeout=1
        ).stdout

        # AppleScript to get frontmost app, copy selection, and return focus
        script = '''
        tell application "System Events"
            -- Get the frontmost app (not Raycast/Terminal)
            set frontApp to name of first application process whose frontmost is true

            -- If frontmost is Terminal/iTerm (because Raycast launched script), get second app
            if frontApp is in {"Terminal", "iTerm2", "iTerm", "Raycast"} then
                try
                    set appList to name of every application process whose visible is true
                    repeat with appName in appList
                        if appName is not in {"Terminal", "iTerm2", "iTerm", "Raycast", "Finder"} then
                            set frontApp to appName
                            exit repeat
                        end if
                    end repeat
                end try
            end if

            -- Activate the app and copy selection
            tell application process frontApp
                set frontmost to true
                delay 0.1
                keystroke "c" using {command down}
            end tell
        end tell
        '''

        subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            timeout=3,
            stderr=subprocess.PIPE
        )

        # Wait for clipboard to update
        time.sleep(0.3)

        # Get new clipboard
        new_clipboard = subprocess.run(
            ["pbpaste"],
            capture_output=True,
            text=True,
            timeout=1
        ).stdout

        # Restore original clipboard immediately
        subprocess.run(
            ["pbcopy"],
            input=original_clipboard,
            text=True,
            timeout=1
        )

        # Check if we captured something different and not empty
        if new_clipboard and new_clipboard != original_clipboard and len(new_clipboard.strip()) > 0:
            return new_clipboard.strip()

        return None
    except Exception as e:
        print(f"⚠️  Selection capture failed: {e}")
        return None


def process_audio_with_vad():
    """Apply Voice Activity Detection and normalization via Sox."""
    if not TEMP_AUDIO.exists():
        return False

    try:
        # Apply normalization + silence trimming (VAD)
        subprocess.run([
            "sox",
            str(TEMP_AUDIO),
            str(TEMP_AUDIO_PROCESSED),
            "gain", "-n", "-3",  # Normalize audio
            "silence", "1", "0.1", "1%",  # Trim silence at start
            "reverse",  # Reverse to trim end
            "silence", "1", "0.1", "1%",
            "reverse"  # Reverse back
        ], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)

        # Replace original with processed
        TEMP_AUDIO_PROCESSED.replace(TEMP_AUDIO)
        return True
    except Exception as e:
        print(f"⚠️  Audio processing failed: {e}")
        # Continue with unprocessed audio
        return False


def record_push_to_talk():
    """Record using push-to-talk - hold SPACE to record."""
    from pynput import keyboard
    import threading

    if TEMP_AUDIO.exists():
        TEMP_AUDIO.unlink()
    if TEMP_AUDIO_PROCESSED.exists():
        TEMP_AUDIO_PROCESSED.unlink()

    print("\n🎙️  PUSH-TO-TALK MODE")
    print("=" * 50)
    print("\n⬇️  HOLD SPACE BAR to record")
    print("⬆️  RELEASE SPACE BAR to stop\n")
    sys.stdout.flush()

    recording = threading.Event()
    rec_process = None

    def on_press(key):
        nonlocal rec_process
        try:
            if key == keyboard.Key.space and not recording.is_set():
                recording.set()
                play_sound(SOUND_START)
                print("\n🔴 RECORDING IN PROGRESS...")
                print("▶️  Speak now (holding SPACE)\n")
                sys.stdout.flush()

                # Start recording with basic settings
                rec_process = subprocess.Popen(
                    ["rec", "-c", "1", "-r", "16000", "-b", "16", str(TEMP_AUDIO)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
        except:
            pass

    def on_release(key):
        nonlocal rec_process
        try:
            if key == keyboard.Key.space and recording.is_set():
                recording.clear()

                # Stop recording
                if rec_process and rec_process.poll() is None:
                    rec_process.terminate()
                    rec_process.wait()

                play_sound(SOUND_STOP)
                print("⏹️  STOPPED\n")
                sys.stdout.flush()
                return False  # Stop listener
        except:
            pass

    # Start listener
    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()

    # Check if we got audio
    if not TEMP_AUDIO.exists() or TEMP_AUDIO.stat().st_size < 1000:
        print("❌ No audio recorded or file too small")
        return False

    print(f"✅ Recorded {TEMP_AUDIO.stat().st_size // 1024}KB")

    # Process audio (VAD + normalization)
    print("🔧 Processing audio...")
    process_audio_with_vad()
    print()

    return True


def transcribe_audio_mlx():
    """
    Transcribe using MLX-Whisper FP16 (Apple Silicon optimized).

    Model: Local FP16 model with Safetensors format (~1.5GB) - READY
    Precision: 16-bit floating point (prevents hallucinations on technical terms)
    Hardware: GPU (Metal Performance Shaders) + Neural Engine
    Performance: ~10x real-time on Apple Silicon
    Custom vocab: the initial_prompt steers technical words.
    """
    print("🚀 Transcription GPU Metal (FP16)...")
    print(f"   ⏳ Chargement: {os.path.basename(WHISPER_SOURCE)}")
    sys.stdout.flush()

    try:
        import mlx_whisper

        if os.path.isdir(WHISPER_SOURCE):
            safetensors_file = os.path.join(WHISPER_SOURCE, "model.safetensors")
            if not os.path.isfile(safetensors_file):
                raise FileNotFoundError(f"model.safetensors manquant dans: {WHISPER_SOURCE}")

        print("   🎯 Transcription Metal (MPS + ANE)...")
        sys.stdout.flush()

        # MLX-Whisper avec modèle Safetensors local (updated libraries)
        # path_or_hf_repo: local models/whisper-fp16, or the public MLX repo id.
        result = mlx_whisper.transcribe(
            str(TEMP_AUDIO),
            path_or_hf_repo=WHISPER_SOURCE,
            initial_prompt=CUSTOM_VOCAB,
            fp16=True,
        )

        print("   ✅ Transcription GPU terminée")
        sys.stdout.flush()

        # Extract text from result
        if isinstance(result, dict) and "text" in result:
            return result["text"].strip()
        else:
            # Fallback: reconstruit depuis segments
            transcription = " ".join([seg["text"] for seg in result.get("segments", [])])
            return transcription.strip()

    except FileNotFoundError as e:
        print(f"❌ Modèle local introuvable: {e}")
        print("⚠️  Fallback: faster-whisper (CPU)...")
        return None
    except Exception as e:
        print(f"❌ MLX error: {type(e).__name__}: {e}")
        print(f"   Path: {WHISPER_SOURCE}")
        if "load_npz" in str(e):
            print("   ⚠️  Format incompatible (libraries not updated?)")
            print("   💡 Vérifiez: pip install --upgrade mlx-whisper safetensors transformers")
        print("⚠️  Fallback: faster-whisper (CPU)...")
        return None


def transcribe_audio_fallback():
    """Fallback transcription using faster-whisper."""
    print("🧠 Transcription en cours (CPU)...")
    print("   ⏳ Chargement du modèle...")
    sys.stdout.flush()

    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("medium", device=WHISPER_DEVICE, compute_type=WHISPER_COMPUTE_TYPE)

        print("   🎯 Analyse audio...")
        sys.stdout.flush()

        segments, info = model.transcribe(str(TEMP_AUDIO), beam_size=3, initial_prompt=CUSTOM_VOCAB)
        transcription = " ".join([segment.text for segment in segments])

        print("   ✅ Transcription terminée")
        sys.stdout.flush()

        return transcription.strip()
    except Exception as e:
        print(f"❌ Transcription error: {e}")
        return None


def transcribe_audio():
    """Main transcription function with automatic fallback."""
    if USE_MLX_WHISPER:
        transcription = transcribe_audio_mlx()
        if transcription:
            return transcription
        # If MLX failed, try fallback

    return transcribe_audio_fallback()


def reformat_with_ai(transcription, context, selected_context=None):
    """Rewrite the transcript with Ollama. keep_alive=0 unloads the model after the call."""
    if context == "raw" or not transcription:
        return transcription

    print(f"\n🚀 Reformatage ({OLLAMA_MODEL})...")
    print(f"   ⏳ Chargement {OLLAMA_MODEL}...")
    sys.stdout.flush()

    try:
        import ollama
        context_instruction = CONTEXT_PROMPTS.get(context, CONTEXT_PROMPTS["document"])
        system_prompt = f"{WRITER_PERSONA}\n\n{context_instruction}"

        # Injection du contexte sélectionné si disponible
        user_message = transcription
        if selected_context:
            user_message = f"CONTEXTE SÉLECTIONNÉ (ne pas modifier) :\n{selected_context}\n\n---\n\nINSTRUCTION VOCALE :\n{transcription}"

        print(f"   🤖 Génération ({OLLAMA_MODEL})...")
        print(f"   ⏳ Génération en cours...")
        sys.stdout.flush()

        # keep_alive=0 unloads the model as soon as this call returns.
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            keep_alive=0
        )

        print("   ✅ Reformatage terminé")
        print("   🤖 Libération de la VRAM (Ollama) après génération...")
        sys.stdout.flush()

        return response['message']['content'].strip()
    except Exception as e:
        print(f"⚠️  Reformatage IA échoué: {e}")
        print("   → Retour de la transcription brute")
        return transcription


def save_result(final_text, raw_transcription, context, whisper_engine, selected_context=None):
    VOICE_NOTES_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    md_file = VOICE_NOTES_DIR / f"{timestamp}.md"
    audio_file = AUDIO_DIR / f"{timestamp}.wav"

    # Enhanced YAML frontmatter with tags
    tags = [context] if context != "raw" else ["transcription"]
    if selected_context:
        tags.append("with-context")

    content = f"""---
date: {datetime.now().isoformat()}
context: {context}
model: {OLLAMA_MODEL if context != 'raw' else 'whisper-only'}
whisper_engine: {whisper_engine}
tags: {tags}
has_selected_context: {bool(selected_context)}
---

{final_text}

---

## Raw Transcription

{raw_transcription}
"""

    if selected_context:
        content += f"""\n---

## Selected Context

{selected_context}
"""

    md_file.write_text(content, encoding="utf-8")

    if TEMP_AUDIO.exists():
        TEMP_AUDIO.rename(audio_file)

    print(f"💾 Saved: {md_file.name}")
    return md_file


def copy_to_clipboard(text):
    try:
        import pyperclip
        pyperclip.copy(text)
        print("📋 Copied to clipboard")
    except Exception as e:
        print(f"⚠️ Clipboard failed: {e}")


def main():
    # Vérification des dépendances au démarrage
    check_dependencies()

    parser = argparse.ArgumentParser(
        description="Push-to-Talk Voice Tool for Apple Silicon"
    )

    # NOUVEAU: Mode FAST vs QUALITY
    parser.add_argument(
        "--mode",
        choices=["fast", "quality"],
        default="quality",
        help="fast: Transcription seule (vitesse max) | quality: Transcription + reformatage IA"
    )

    # Context (seulement utilisé en mode QUALITY)
    parser.add_argument(
        "--context",
        choices=["email", "slack", "prompt", "document", "raw"],
        default="document",
        help="Type de reformatage (uniquement en mode quality)"
    )

    args = parser.parse_args()

    # Affichage du mode sélectionné
    if args.mode == "fast":
        print("\n⚡ FAST MODE : Transcript only (no reformat)\n")
    else:
        print(f"\n✨Transcription + IA Reformatting ({args.context})\n")

    # Capture du texte sélectionné (passé via variable d'environnement par le script Raycast)
    selected_context = None
    if args.mode == "quality":
        print("📋 Checking for selected text...")
        # Read from environment variable set by Raycast wrapper script
        selected_context = os.environ.get("SELECTED_CONTEXT", "").strip()
        if selected_context:
            print(f"✅ Captured {len(selected_context)} chars of context\n")
        else:
            print("ℹ️  No text selected, continuing without context\n")

    # Enregistrement push-to-talk
    if not record_push_to_talk():
        sys.exit(1)

    # Transcription
    transcription = transcribe_audio()
    if not transcription:
        print("❌ Empty transcription")
        sys.exit(1)

    whisper_engine = "mlx-whisper" if USE_MLX_WHISPER else "faster-whisper"
    print(f"\n📝 Transcription ({len(transcription)} chars)")

    # FLUX RAPIDE : On s'arrête ici (pas de reformatage)
    if args.mode == "fast":
        final_text = transcription
        context_used = "raw"

    # FLUX QUALITÉ : Reformatage IA
    else:
        final_text = reformat_with_ai(transcription, args.context, selected_context)
        context_used = args.context

    # Affichage du résultat
    print("\n" + "=" * 60)
    if args.mode == "fast":
        print("⚡ RÉSULTAT (RAPIDE - copié dans le clipboard)")
    else:
        print("✨ RÉSULTAT (QUALITÉ - copié dans le clipboard)")
    print("=" * 60 + "\n")
    print(final_text)
    print("\n" + "=" * 60 + "\n")

    # Sauvegarde & Copie
    save_result(final_text, transcription, context_used, whisper_engine, selected_context)
    copy_to_clipboard(final_text)

    play_sound(SOUND_SUCCESS)
    print("✅ Done!\n")


if __name__ == "__main__":
    main()
