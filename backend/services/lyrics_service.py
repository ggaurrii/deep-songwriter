"""
services/lyrics_service.py - Lyrics generation service (placeholder).

PLANNED:
    - Load trained LyricsTransformer
    - Accept prompt + emotion
    - Generate lyrics text
    - Return structured verse/chorus output

Current Status:
    Placeholder only. Returns dummy text until lyrics model is trained.
"""


class LyricsService:
    """
    Placeholder lyrics generation service.
    Will call ai_models/lyrics/generate.py once the model is trained.
    """

    def __init__(self):
        self.model_loaded = False
        print("[LyricsService] Placeholder mode - lyrics model not yet trained.")

    def is_loaded(self) -> bool:
        """Returns True if the lyrics model is loaded."""
        return self.model_loaded

    def generate(self,
                 prompt:    str = None,
                 emotion:   str = "neutral",
                 max_lines: int = 8) -> dict:
        """
        Generate song lyrics.

        Parameters
        ----------
        prompt    : text prompt / theme
        emotion   : mood string
        max_lines : number of lyric lines to generate

        Returns
        -------
        dict with keys: lyrics, verse, chorus, emotion

        TODO: Replace placeholder with actual model call:
            from ai_models.lyrics.generate import generate_lyrics
            text = generate_lyrics(prompt=prompt, temperature=0.9)
        """
        # Placeholder response until model is trained
        placeholder = {
            "happy"   : ["The sun is shining bright today",
                         "Every moment feels like gold",
                         "Dancing in the light of day",
                         "A story waiting to be told"],
            "sad"     : ["The rain keeps falling down",
                         "Empty streets and fading light",
                         "Lost inside this lonely town",
                         "Searching through the endless night"],
            "peaceful": ["Gentle breeze through the trees",
                         "Still waters, calm and wide",
                         "Find your rest, find your ease",
                         "Let the quiet be your guide"],
            "neutral" : ["Words are flowing like a stream",
                         "Thoughts that drift across the sky",
                         "Nothing is quite what it seems",
                         "Time keeps moving, waving goodbye"],
        }

        lines  = placeholder.get(
            (emotion or "neutral").lower(),
            placeholder["neutral"]
        )
        verse  = lines[:4]
        chorus = [f"This is the song of {emotion or 'the soul'}",
                  "Rising up through the dark",
                  "Finding the light, making us whole",
                  "Singing straight from the heart"]

        return {
            "lyrics" : "\n".join(verse + ["", "--- CHORUS ---", ""] + chorus),
            "verse"  : verse,
            "chorus" : chorus,
            "emotion": emotion or "neutral",
            "note"   : "Placeholder lyrics. Train lyrics model for real output.",
        }
