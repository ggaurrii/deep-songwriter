"""
dataset.py - Build sliding-window sequences from preprocessed piano rolls.
Each sample: X = window of SEQ_LEN timesteps, y = next timestep.
"""

import os
import glob
import numpy as np
from torch.utils.data import Dataset, DataLoader

PROCESSED_DIR = "data/processed"
SEQ_LEN       = 16


class MelodyDataset(Dataset):
    """
    PyTorch Dataset - loads .npy piano rolls and creates
    (input_sequence, target_step) pairs using a sliding window.
    """

    def __init__(self, processed_dir=PROCESSED_DIR, seq_len=SEQ_LEN):
        self.seq_len = seq_len
        self.X, self.y = self._load_sequences(processed_dir, seq_len)

    @staticmethod
    def _load_sequences(processed_dir, seq_len):
        """Load all .npy files and create sliding window (X, y) pairs."""
        npy_files = glob.glob(
            os.path.join(processed_dir, "**", "*.npy"), recursive=True
        )
        if not npy_files:
            raise FileNotFoundError(
                f"No .npy files found in '{processed_dir}'. Run preprocess.py first."
            )

        all_X, all_y = [], []
        for fpath in npy_files:
            roll = np.load(fpath)           # (T, 128)
            if roll.shape[0] <= seq_len:
                continue
            for start in range(len(roll) - seq_len):
                all_X.append(roll[start : start + seq_len])
                all_y.append(roll[start + seq_len])

        if not all_X:
            raise RuntimeError("No sequences extracted. Check your data.")

        X = np.array(all_X, dtype=np.float32)
        y = np.array(all_y, dtype=np.float32)
        print(f"[dataset] Loaded {X.shape[0]:,} sequences from {len(npy_files)} files.")
        return X, y

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):
        import torch
        return torch.tensor(self.X[idx]), torch.tensor(self.y[idx])


def get_dataloader(processed_dir=PROCESSED_DIR, seq_len=SEQ_LEN,
                   batch_size=64, shuffle=True, num_workers=0):
    """Build a DataLoader ready for training."""
    dataset = MelodyDataset(processed_dir=processed_dir, seq_len=seq_len)
    return DataLoader(dataset, batch_size=batch_size,
                      shuffle=shuffle, num_workers=num_workers)


if __name__ == "__main__":
    ds = MelodyDataset()
    x, y = ds[0]
    print(f"Sample X shape: {x.shape}, y shape: {y.shape}")
