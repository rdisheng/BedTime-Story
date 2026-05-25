import os
from typing import Optional


def get_audio_duration(file_path: str) -> Optional[int]:
    """Return audio duration in seconds, or None if unable to determine."""
    try:
        from mutagen import File as MutagenFile
        audio = MutagenFile(file_path)
        if audio and audio.info:
            return int(audio.info.length)
    except Exception:
        pass
    return None
