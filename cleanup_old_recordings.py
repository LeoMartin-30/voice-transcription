#!/usr/bin/env python3
"""
Cleanup old voice recordings older than 7 days
Run automatically via launchd or manually
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta

# Configuration
VOICE_NOTES_DIR = Path.home() / "Documents" / "VoiceNotes"
AUDIO_DIR = VOICE_NOTES_DIR / "audio"
RETENTION_DAYS = 7

def cleanup_old_files():
    """Remove files older than RETENTION_DAYS."""

    if not VOICE_NOTES_DIR.exists():
        print("📁 VoiceNotes directory doesn't exist yet")
        return 0

    cutoff_date = datetime.now() - timedelta(days=RETENTION_DAYS)
    deleted_count = 0

    print(f"🧹 Cleaning files older than {RETENTION_DAYS} days...")
    print(f"📅 Cutoff date: {cutoff_date.strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Clean markdown files
    if VOICE_NOTES_DIR.exists():
        for md_file in VOICE_NOTES_DIR.glob("*.md"):
            file_mtime = datetime.fromtimestamp(md_file.stat().st_mtime)

            if file_mtime < cutoff_date:
                file_age_days = (datetime.now() - file_mtime).days
                print(f"🗑️  Deleting: {md_file.name} (age: {file_age_days} days)")
                md_file.unlink()
                deleted_count += 1

    # Clean audio files
    if AUDIO_DIR.exists():
        for wav_file in AUDIO_DIR.glob("*.wav"):
            file_mtime = datetime.fromtimestamp(wav_file.stat().st_mtime)

            if file_mtime < cutoff_date:
                file_age_days = (datetime.now() - file_mtime).days
                print(f"🗑️  Deleting: audio/{wav_file.name} (age: {file_age_days} days)")
                wav_file.unlink()
                deleted_count += 1

    print(f"\n✅ Cleanup complete: {deleted_count} files deleted")

    # Show remaining files count
    remaining_md = len(list(VOICE_NOTES_DIR.glob("*.md")))
    remaining_wav = len(list(AUDIO_DIR.glob("*.wav"))) if AUDIO_DIR.exists() else 0
    print(f"📊 Remaining: {remaining_md} markdown files, {remaining_wav} audio files")

    return deleted_count


def main():
    """Main cleanup function."""
    print("=" * 60)
    print("🎙️  Voice Recordings Cleanup")
    print("=" * 60 + "\n")

    try:
        deleted = cleanup_old_files()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error during cleanup: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
