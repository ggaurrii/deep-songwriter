"""
preprocess.py - Load MIDI files, convert to piano roll, save as numpy arrays.
Pipeline: MIDI files -> piano roll (128 notes) -> normalized timesteps -> .npy
"""

import os
import glob
import numpy as np
import pretty_midi

MIDI_DIR       = "data/raw/midi"
OUTPUT_DIR     = "data/processed"
FS             = 8      # frames per second (8 = 16th-note resolution at 120 BPM)
PIANO_ROLL_DIM = 128    # MIDI note range


def midi_to_piano_roll(midi_path, fs=FS):
    """Load a MIDI file and return a binary piano roll (128, T)."""
    pm = pretty_midi.PrettyMIDI(midi_path)
    piano_roll = pm.get_piano_roll(fs=fs)
    piano_roll = (piano_roll > 0).astype(np.float32)
    return piano_roll


def normalize_length(piano_roll, resolution=16):
    """Trim piano roll so its length is a multiple of resolution."""
    T = piano_roll.shape[1]
    trimmed_len = (T // resolution) * resolution
    if trimmed_len == 0:
        return None
    return piano_roll[:, :trimmed_len]


def transpose_to_time_first(piano_roll):
    """Convert (128, T) -> (T, 128)."""
    return piano_roll.T


def preprocess_all(midi_dir=MIDI_DIR, output_dir=OUTPUT_DIR, fs=FS, resolution=16):
    """
    Process all MIDI files in midi_dir and save as .npy arrays to output_dir.
    """
    os.makedirs(output_dir, exist_ok=True)

    patterns = [
        os.path.join(midi_dir, "**", "*.mid"),
        os.path.join(midi_dir, "**", "*.midi"),
    ]
    midi_files = []
    for pat in patterns:
        midi_files.extend(glob.glob(pat, recursive=True))

    if not midi_files:
        print(f"[preprocess] No MIDI files found in '{midi_dir}'")
        print(f"[preprocess] Add .mid files to {midi_dir} and run again.")
        return

    saved = 0
    for midi_path in midi_files:
        try:
            roll = midi_to_piano_roll(midi_path, fs=fs)
            roll = normalize_length(roll, resolution=resolution)
            if roll is None:
                print(f"[preprocess] Skipping (too short): {midi_path}")
                continue
            roll = transpose_to_time_first(roll)

            rel = os.path.relpath(midi_path, midi_dir)
            base = os.path.splitext(rel)[0].replace(os.sep, "_")
            out_path = os.path.join(output_dir, base + ".npy")
            np.save(out_path, roll)
            print(f"[preprocess] Saved {roll.shape} -> {out_path}")
            saved += 1
        except Exception as exc:
            print(f"[preprocess] Error processing {midi_path}: {exc}")

    print(f"[preprocess] Done - {saved}/{len(midi_files)} files processed.")


if __name__ == "__main__":
    preprocess_all()
