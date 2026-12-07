#!/usr/bin/env python3
"""Test simple du Push-to-Talk"""
from pynput import keyboard
import subprocess
from pathlib import Path

TEMP_AUDIO = Path("/tmp/voice_test.wav")
SOUND_START = "/System/Library/Sounds/Tink.aiff"
SOUND_STOP = "/System/Library/Sounds/Basso.aiff"

def play_sound(sound_path):
    try:
        subprocess.run(["afplay", sound_path], check=False, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    except:
        pass

def test_ptt():
    import threading
    
    if TEMP_AUDIO.exists():
        TEMP_AUDIO.unlink()
    
    print("\n🎙️  TEST PUSH-TO-TALK")
    print("=" * 50)
    print("\n⬇️  MAINTENEZ ESPACE pour enregistrer")
    print("⬆️  RELÂCHEZ ESPACE pour arrêter\n")
    
    recording = threading.Event()
    rec_process = None
    
    def on_press(key):
        nonlocal rec_process
        try:
            if key == keyboard.Key.space and not recording.is_set():
                recording.set()
                play_sound(SOUND_START)
                print("\n🔴 ENREGISTREMENT EN COURS...")
                print("▶️  Parlez maintenant (maintenez ESPACE)\n")
                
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
                
                if rec_process and rec_process.poll() is None:
                    rec_process.terminate()
                    rec_process.wait()
                
                play_sound(SOUND_STOP)
                print("⏹️  ARRÊTÉ\n")
                
                if TEMP_AUDIO.exists():
                    size = TEMP_AUDIO.stat().st_size
                    print(f"✅ Audio enregistré: {size // 1024}KB")
                    print(f"   Fichier: {TEMP_AUDIO}")
                else:
                    print("❌ Pas d'audio enregistré")
                
                return False  # Stop listener
        except:
            pass
    
    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()
    
    print("\n✅ Test terminé!\n")

if __name__ == "__main__":
    test_ptt()
