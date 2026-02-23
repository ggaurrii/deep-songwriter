"""
routes/music.py - API routes for music generation.
Updated: Returns WAV for browser playback. Separate endpoint for MIDI download.
"""

import os
from fastapi           import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic          import BaseModel, Field
from typing            import Optional

from backend.services.melody_service import MelodyService
from backend.services.lyrics_service import LyricsService

router         = APIRouter()
melody_service = MelodyService()
lyrics_service = LyricsService()


class GenerateMusicRequest(BaseModel):
    prompt      : Optional[str]   = Field(default=None)
    emotion     : Optional[str]   = Field(default="neutral")
    steps       : Optional[int]   = Field(default=200, ge=50, le=1000)
    temperature : Optional[float] = Field(default=None, ge=0.1, le=2.0)


@router.post("/generate-music", summary="Generate an AI melody (returns WAV)")
def generate_music(request: GenerateMusicRequest):
    """
    Generate a melody and return a WAV file for direct browser playback.
    Headers include path to MIDI file for download.
    """
    try:
        result = melody_service.generate(
            prompt=request.prompt, emotion=request.emotion,
            steps=request.steps,  temperature=request.temperature,
        )

        wav_path = result["file_path"]
        if not os.path.exists(wav_path):
            raise HTTPException(status_code=500, detail="WAV file not created.")

        return FileResponse(
            path       = wav_path,
            media_type = "audio/wav",
            filename   = os.path.basename(wav_path),
            headers    = {
                "X-Duration-Seconds": str(result["duration_s"]),
                "X-Note-Count"      : str(result["note_count"]),
                "X-Emotion"         : result["emotion"],
                "X-Midi-Path"       : result["midi_path"],
                "Access-Control-Expose-Headers": "X-Duration-Seconds,X-Note-Count,X-Emotion,X-Midi-Path",
            }
        )

    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation error: {str(e)}")


@router.get("/generate-music/info", summary="Model info")
def generation_info():
    return {
        "model"             : "MelodyLSTM",
        "architecture"      : "2-layer LSTM, hidden_size=128",
        "supported_emotions": ["happy", "sad", "angry", "peaceful", "neutral"],
        "output_format"     : "WAV (playback) + MIDI (download)",
        "model_loaded"      : melody_service.is_loaded(),
    }
