"""
lyrics/train.py - Placeholder for Lyrics Model Training Pipeline.

PLANNED:
    1. Load lyrics dataset (CSV/JSONL)
    2. Tokenize with BPE tokenizer
    3. Fine-tune LyricsTransformer with causal LM loss
    4. Save best checkpoint
"""

LYRICS_DATA_PATH = "data/raw/lyrics"
MODEL_SAVE_PATH  = "data/models/lyrics_transformer.pt"


def train(data_path=LYRICS_DATA_PATH, model_save_path=MODEL_SAVE_PATH,
          epochs=20, batch_size=32, lr=3e-4, max_seq_len=512):
    """Placeholder training loop. Implement once lyrics dataset is ready."""
    print("[lyrics/train] Training pipeline not yet implemented.")
    print(f"  Add lyrics data to {data_path} and implement this function.")


if __name__ == "__main__":
    train()
