# Voice-to-Text

Transcription vocale locale pour macOS Apple Silicon. Push-to-talk, Whisper sur le GPU, reformulation optionnelle via Ollama. Rien ne quitte la machine.

## Installation

### 1. Prérequis

```bash
brew install sox
brew install ollama
ollama serve
ollama pull qwen2.5:14b
```

`qwen2.5:14b` est le modèle par défaut (`OLLAMA_MODEL` dans `voice_ptt.py`).

### 2. Python

Depuis ce dossier :

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Raycast

Ajoutez le dossier `scripts/` de ce dépôt : Extensions → Script Commands → Add Directories.

### 4. Permissions macOS

- Microphone : Réglages Système → Confidentialité → Microphone → Raycast
- Accessibilité : même panneau, pour la détection de la barre espace

## Utilisation

Scripts Raycast :

- **PTT Voice Raw** — transcription brute
- **PTT Voice Email** — email
- **PTT Voice Slack** — message court
- **PTT Voice AI Prompt** — prompt structuré
- **PTT Voice Document** — note

1. Lancez un script
2. Maintenez Espace pour enregistrer
3. Relâchez pour transcrire
4. Le texte est copié dans le presse-papiers

Les notes atterrissent dans `~/Documents/VoiceNotes/`.

Raccourci : Raycast → Script Commands → clic droit sur un script → Record Hotkey.

## Modèles

- **Whisper** : `models/whisper-fp16` s'il contient `model.safetensors`. Sinon, au premier lancement, téléchargement de `mlx-community/whisper-large-v3-turbo`. Secours CPU : faster-whisper `medium`.
- **Ollama** : `qwen2.5:14b`. Le modèle est déchargé après chaque appel (`keep_alive=0`).
- **Vocabulaire** : `CUSTOM_VOCAB` dans `voice_ptt.py`.
- **Ton** : `WRITER_PERSONA` dans le même fichier.

## Nettoyage

`cleanup_old_recordings.py` supprime les notes et les wav de plus de 7 jours. Lancez « Cleanup Old Recordings » dans Raycast, ou le script à la main.

## Dépannage

Pas de son : `rec -c 1 -r 16000 -b 16 /tmp/test.wav trim 0 3`

La barre espace ne réagit pas : Raycast doit être coché dans Accessibilité.

Ollama muet : `ollama list`, puis `ollama serve`.

La première transcription télécharge le modèle Whisper. Les suivantes réutilisent le cache.
