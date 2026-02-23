"""
lyrics/generate.py - Placeholder for Lyrics Generation Pipeline.

PLANNED:
    1. Load trained LyricsTransformer
    2. Accept text prompt (theme / mood)
    3. Autoregressively sample with top-k / nucleus sampling
    4. Return formatted lyrics text
"""

MODEL_PATH = "data/models/lyrics_transformer.pt"


def generate_lyrics(prompt, model_path=MODEL_PATH, max_new_tokens=256,
                    temperature=0.9, top_k=50, top_p=0.95, melody_vector=None):
    """Placeholder lyrics generator. Returns empty string until implemented."""
    print("[lyrics/generate] Not yet implemented. Train the model first.")
    print(f"  Prompt: '{prompt[:60]}'")
    return ""


if __name__ == "__main__":
    result = generate_lyrics(prompt="Under the silver moonlight")
    if result:
        print(result)
