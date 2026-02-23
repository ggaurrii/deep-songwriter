"""
generate.py - Load trained MelodyLSTM and generate a melody.

Usage:
    python -m ai_models.melody.generate
    python -m ai_models.melody.generate --steps 200 --mode probabilistic
"""

import argparse
import numpy as np
import torch

from ai_models.melody.model import build_model
from ai_models.melody.utils import piano_roll_to_midi

MODEL_PATH  = "data/models/melody_lstm.pt"
OUTPUT_PATH = "data/generated/output.mid"
SEQ_LEN     = 16
GEN_STEPS   = 200
THRESHOLD   = 0.5
TEMPERATURE = 1.0


def load_model(model_path, hidden_size=128, num_layers=2, device=None):
    """Load a saved MelodyLSTM from a .pt file."""
    if device is None:
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = build_model(hidden_size=hidden_size, num_layers=num_layers)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.to(device)
    model.eval()
    print(f"[generate] Model loaded from '{model_path}'")
    return model


def load_seed(seed_source, seq_len=SEQ_LEN):
    """Prepare a seed sequence (seq_len, 128) from a .npy path or array."""
    if isinstance(seed_source, str):
        roll = np.load(seed_source).astype(np.float32)
    else:
        roll = np.array(seed_source, dtype=np.float32)
    if roll.shape[0] < seq_len:
        pad  = np.zeros((seq_len - roll.shape[0], 128), dtype=np.float32)
        roll = np.vstack([pad, roll])
    return roll[:seq_len]


def sample_step(probs, mode="probabilistic", threshold=THRESHOLD, temperature=TEMPERATURE):
    """Convert note probabilities to a binary timestep."""
    if mode == "threshold":
        return (probs >= threshold).astype(np.float32)
    p = np.clip(probs, 1e-7, 1 - 1e-7)
    logits   = np.log(p / (1 - p)) / temperature
    p_scaled = 1 / (1 + np.exp(-logits))
    return (np.random.rand(128) < p_scaled).astype(np.float32)


def generate(model, seed, steps=GEN_STEPS, mode="probabilistic",
             threshold=THRESHOLD, temperature=TEMPERATURE, device=None):
    """Autoregressively generate `steps` new timesteps."""
    if device is None:
        device = next(model.parameters()).device
    model.eval()
    generated = []
    window = torch.tensor(seed, dtype=torch.float32).unsqueeze(0).to(device)
    hidden = None
    with torch.no_grad():
        for _ in range(steps):
            probs_tensor, hidden = model(window, hidden)
            probs     = probs_tensor.squeeze(0).cpu().numpy()
            note_step = sample_step(probs, mode=mode,
                                    threshold=threshold, temperature=temperature)
            generated.append(note_step)
            new_step = torch.tensor(note_step, dtype=torch.float32).unsqueeze(0).unsqueeze(0).to(device)
            window   = torch.cat([window[:, 1:, :], new_step], dim=1)
    print(f"[generate] Generated {steps} timesteps.")
    return np.array(generated, dtype=np.float32)


def generate_melody(model_path=MODEL_PATH, seed_source=None, output_path=OUTPUT_PATH,
                    steps=GEN_STEPS, seq_len=SEQ_LEN, mode="probabilistic",
                    threshold=THRESHOLD, temperature=TEMPERATURE, fs=8, tempo=120.0):
    """End-to-end: load model -> seed -> generate -> save MIDI."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model  = load_model(model_path, device=device)
    if seed_source is None:
        seed = np.zeros((seq_len, 128), dtype=np.float32)
        print("[generate] Using silent seed.")
    else:
        seed = load_seed(seed_source, seq_len=seq_len)
    piano_roll = generate(model, seed, steps=steps, mode=mode,
                          threshold=threshold, temperature=temperature, device=device)
    return piano_roll_to_midi(piano_roll, output_path=output_path, fs=fs, tempo=tempo)


def parse_args():
    p = argparse.ArgumentParser(description="Generate melody")
    p.add_argument("--model_path",  default=MODEL_PATH)
    p.add_argument("--seed_path",   default=None)
    p.add_argument("--output",      default=OUTPUT_PATH)
    p.add_argument("--steps",       type=int,   default=GEN_STEPS)
    p.add_argument("--seq_len",     type=int,   default=SEQ_LEN)
    p.add_argument("--mode",        default="probabilistic",
                   choices=["threshold", "probabilistic"])
    p.add_argument("--threshold",   type=float, default=THRESHOLD)
    p.add_argument("--temperature", type=float, default=TEMPERATURE)
    p.add_argument("--fs",          type=int,   default=8)
    p.add_argument("--tempo",       type=float, default=120.0)
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    out  = generate_melody(
        model_path=args.model_path, seed_source=args.seed_path,
        output_path=args.output, steps=args.steps, seq_len=args.seq_len,
        mode=args.mode, threshold=args.threshold, temperature=args.temperature,
        fs=args.fs, tempo=args.tempo,
    )
    print(f"[generate] MIDI saved -> {out}")
