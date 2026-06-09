"""TTS engine using edge-tts."""
import asyncio
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


async def _synthesize(text: str, voice: str, output_path: str):
    import edge_tts
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_path)


def text_to_speech(text: str, voice: str, output_path: Path) -> Path:
    """Convert text to speech using edge-tts. Returns output path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    str_path = str(output_path)
    logger.info(f"Generating audio: {str_path} (voice={voice})")
    asyncio.run(_synthesize(text, voice, str_path))
    logger.info(f"Audio saved: {str_path}")
    return output_path
