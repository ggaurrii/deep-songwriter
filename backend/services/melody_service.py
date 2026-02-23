"""
services/melody_service.py - Melody generation business logic.
Updated: Returns WAV file for browser playback + MIDI for download.
"""

import os
import time
import numpy as np
import torch
import wave
import struct

from ai_models.melody.model    import build_model
from ai_models.melody.generate import generate
from ai_models.melody.utils    import piano_roll_to_midi, piano_roll_stats

MODEL_PATH    = os.path.join("data", "models", "melody_lstm.pt")
OUTPUT_DIR    = os.path.join("data", "generated")
PROCESSED_DIR = os.path.join("data", "processed")
SEQ_LEN       = 16

EMOTION_TEMPERATURE = {
    "happy"   : 1.2,
    "sad"     : 0.7,
    "angry"   : 1.5,
    "peaceful": 0.6,
    "neutral" : 1.0,
}

EMOTION_TEMPO = {
    "happy"   : 140.0,
    "sad"     : 70.0,
    "angry"   : 160.0,
    "peaceful": 80.0,
    "neutral" : 120.0,
}

# MIDI note -> frequency (Hz)
def midi_note_to_freq(note):
    return 440.0 * (2.0 ** ((note - 69) / 12.0))


def piano_roll_to_wav(piano_roll, output_path, fs=8, tempo=120.0, sample_rate=22050):
    """
    Convert a binary piano roll to a WAV file using sine wave synthesis.
    This allows direct browser playback without any external dependencies.

    Parameters
    ----------
    piano_roll  : np.ndarray  shape (T, 128)
    output_path : str
    fs          : int   - piano roll frames per second
    tempo       : float - BPM (affects note feel)
    sample_rate : int   - audio sample rate
    """
    frame_duration = 1.0 / fs          # seconds per piano roll frame
    T              = piano_roll.shape[0]
    total_duration = T * frame_duration
    total_samples  = int(total_duration * sample_rate)

    audio = np.zeros(total_samples, dtype=np.float64)

    for pitch in range(128):
        pitch_track   = piano_roll[:, pitch]
        note_on_frame = None

        for frame in range(T):
            active = pitch_track[frame] > 0.5
            if active and note_on_frame is None:
                note_on_frame = frame
            elif not active and note_on_frame is not None:
                # Synthesize this note
                start_s  = note_on_frame * frame_duration
                end_s    = frame * frame_duration
                duration = end_s - start_s

                freq         = midi_note_to_freq(pitch)
                start_sample = int(start_s * sample_rate)
                num_samples  = int(duration * sample_rate)

                if num_samples > 0:
                    t        = np.linspace(0, duration, num_samples, endpoint=False)
                    # Sine wave with harmonics for a richer piano-like tone
                    tone     = (
                        0.5  * np.sin(2 * np.pi * freq * t) +
                        0.25 * np.sin(2 * np.pi * freq * 2 * t) +
                        0.1  * np.sin(2 * np.pi * freq * 3 * t)
                    )
                    # ADSR envelope
                    attack   = int(0.01 * sample_rate)
                    decay    = int(0.05 * sample_rate)
                    release  = int(0.1  * sample_rate)
                    envelope = np.ones(num_samples)
                    if attack > 0:
                        envelope[:min(attack, num_samples)] = np.linspace(0, 1, min(attack, num_samples))
                    if decay > 0 and attack < num_samples:
                        d_end = min(attack + decay, num_samples)
                        envelope[attack:d_end] = np.linspace(1, 0.7, d_end - attack)
                    if release > 0 and num_samples > release:
                        envelope[-release:] = np.linspace(0.7, 0, release)

                    end_sample = min(start_sample + num_samples, total_samples)
                    actual_len = end_sample - start_sample
                    audio[start_sample:end_sample] += tone[:actual_len] * envelope[:actual_len] * 0.3

                note_on_frame = None

        # Close any note still active at end
        if note_on_frame is not None:
            start_s      = note_on_frame * frame_duration
            end_s        = T * frame_duration
            duration     = end_s - start_s
            freq         = midi_note_to_freq(pitch)
            start_sample = int(start_s * sample_rate)
            num_samples  = int(duration * sample_rate)
            if num_samples > 0:
                t    = np.linspace(0, duration, num_samples, endpoint=False)
                tone = 0.5 * np.sin(2 * np.pi * freq * t)
                end_sample = min(start_sample + num_samples, total_samples)
                actual_len = end_sample - start_sample
                audio[start_sample:end_sample] += tone[:actual_len] * 0.3

    # Normalize to prevent clipping
    max_val = np.max(np.abs(audio))
    if max_val > 0:
        audio = audio / max_val * 0.85

    # Convert to 16-bit PCM and write WAV
    audio_int = (audio * 32767).astype(np.int16)
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with wave.open(output_path, "w") as wf:
        wf.setnchannels(1)         # mono
        wf.setsampwidth(2)         # 16-bit
        wf.setframerate(sample_rate)
        wf.writeframes(audio_int.tobytes())

    print(f"[utils] WAV saved -> {output_path} ({total_duration:.1f}s)")
    return output_path


class MelodyService:
    """Service that loads the trained model and handles generation."""

    def __init__(self):
        self.model  = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self._load_model()

    def _load_model(self):
        if not os.path.exists(MODEL_PATH):
            print(f"[MelodyService] WARNING: Model not found at '{MODEL_PATH}'.")
            return
        try:
            self.model = build_model(hidden_size=128, num_layers=2)
            self.model.load_state_dict(torch.load(MODEL_PATH, map_location=self.device))
            self.model.to(self.device)
            self.model.eval()
            print(f"[MelodyService] Model loaded from '{MODEL_PATH}'")
        except Exception as e:
            print(f"[MelodyService] ERROR loading model: {e}")
            self.model = None

    def is_loaded(self):
        return self.model is not None

    def _get_seed(self, emotion):
        import glob
        npy_files = glob.glob(os.path.join(PROCESSED_DIR, "*.npy"))
        if npy_files:
            chosen = np.random.choice(npy_files)
            roll   = np.load(chosen).astype(np.float32)
            if roll.shape[0] >= SEQ_LEN:
                start = np.random.randint(0, max(1, roll.shape[0] - SEQ_LEN))
                print(f"[MelodyService] Seed loaded from '{os.path.basename(chosen)}'")
                return roll[start : start + SEQ_LEN]
        print("[MelodyService] Using silent seed.")
        return np.zeros((SEQ_LEN, 128), dtype=np.float32)

    def generate(self, prompt=None, emotion="neutral", steps=200, temperature=None):
        """Generate melody, return both WAV (for playback) and MIDI (for download)."""
        if not self.is_loaded():
            raise FileNotFoundError("Model not loaded. Run: python -m ai_models.melody.train")

        if temperature is None:
            temperature = EMOTION_TEMPERATURE.get((emotion or "neutral").lower(), 1.0)

        tempo = EMOTION_TEMPO.get((emotion or "neutral").lower(), 120.0)
        seed  = self._get_seed(emotion)

        piano_roll = generate(
            model=self.model, seed=seed, steps=steps,
            mode="probabilistic", temperature=temperature, device=self.device,
        )

        os.makedirs(OUTPUT_DIR, exist_ok=True)
        timestamp   = int(time.time())
        emotion_tag = (emotion or "neutral").lower()

        # Save MIDI (for download)
        midi_path = os.path.join(OUTPUT_DIR, f"melody_{emotion_tag}_{timestamp}.mid")
        piano_roll_to_midi(piano_roll, output_path=midi_path, fs=8, tempo=tempo)

        # Save WAV (for browser playback)
        wav_path = os.path.join(OUTPUT_DIR, f"melody_{emotion_tag}_{timestamp}.wav")
        piano_roll_to_wav(piano_roll, output_path=wav_path, fs=8, tempo=tempo)

        stats = piano_roll_stats(piano_roll)

        return {
            "file_path" : wav_path,    # WAV for browser
            "midi_path" : midi_path,   # MIDI for download
            "duration_s": stats["timesteps"] / 8.0,
            "note_count": stats["active_notes"],
            "emotion"   : emotion_tag,
            "temperature": temperature,
        }
