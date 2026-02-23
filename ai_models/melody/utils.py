"""
utils.py - Convert piano rolls to playable MIDI files.

Piano roll convention:
    Shape  : (T, 128)  - rows=timesteps, cols=MIDI pitch (0-127)
    Values : binary float32 (0.0=off, 1.0=on)
    Time   : each row = 1/fs seconds
"""

import os
import numpy as np
import pretty_midi

DEFAULT_FS       = 8
DEFAULT_TEMPO    = 120.0
DEFAULT_PROGRAM  = 0      # Acoustic Grand Piano
DEFAULT_VELOCITY = 80


def piano_roll_to_midi(piano_roll, output_path, fs=DEFAULT_FS,
                       tempo=DEFAULT_TEMPO, program=DEFAULT_PROGRAM,
                       velocity=DEFAULT_VELOCITY):
    """
    Convert a binary piano roll (T, 128) to a playable .mid file.
    Groups consecutive active frames per pitch into Note-On/Off events.
    """
    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    pm         = pretty_midi.PrettyMIDI(initial_tempo=tempo)
    instrument = pretty_midi.Instrument(program=program, name="Generated Melody")
    frame_dur  = 1.0 / fs
    T, _       = piano_roll.shape

    for pitch in range(128):
        pitch_track  = piano_roll[:, pitch]
        note_on_frame = None

        for frame in range(T):
            active = pitch_track[frame] > 0.5
            if active and note_on_frame is None:
                note_on_frame = frame
            elif not active and note_on_frame is not None:
                instrument.notes.append(pretty_midi.Note(
                    velocity=velocity, pitch=pitch,
                    start=note_on_frame * frame_dur,
                    end=frame * frame_dur,
                ))
                note_on_frame = None

        if note_on_frame is not None:
            instrument.notes.append(pretty_midi.Note(
                velocity=velocity, pitch=pitch,
                start=note_on_frame * frame_dur,
                end=T * frame_dur,
            ))

    pm.instruments.append(instrument)
    pm.write(output_path)
    print(f"[utils] MIDI saved -> {output_path} "
          f"({len(instrument.notes)} notes, {T * frame_dur:.1f}s @ {tempo:.0f} BPM)")
    return output_path


def piano_roll_stats(piano_roll):
    """Return basic stats about a piano roll for debugging."""
    T, _         = piano_roll.shape
    active       = piano_roll.sum(axis=0)
    pitches_used = np.where(active > 0)[0]
    return {
        "timesteps"     : T,
        "active_notes"  : int(piano_roll.sum()),
        "density"       : float(piano_roll.mean()),
        "pitch_range"   : (int(pitches_used.min()), int(pitches_used.max()))
                          if len(pitches_used) > 0 else (None, None),
        "unique_pitches": len(pitches_used),
    }


if __name__ == "__main__":
    # Smoke-test: C-major arpeggio
    roll = np.zeros((32, 128), dtype=np.float32)
    for i, pitch in enumerate([60, 64, 67, 72]):
        roll[i*8 : (i+1)*8, pitch] = 1.0
    piano_roll_to_midi(roll, output_path="data/generated/test_cmaj.mid", fs=8)
    print(piano_roll_stats(roll))
