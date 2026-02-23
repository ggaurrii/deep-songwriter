"""
train.py - Train the MelodyLSTM model.

Usage:
    python -m ai_models.melody.train
    python -m ai_models.melody.train --epochs 50 --batch_size 128
"""

import os
import argparse
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split

from ai_models.melody.dataset import MelodyDataset
from ai_models.melody.model   import build_model

PROCESSED_DIR = "data/processed"
MODEL_DIR     = "data/models"
MODEL_NAME    = "melody_lstm.pt"
SEQ_LEN       = 16
BATCH_SIZE    = 64
EPOCHS        = 50
LR            = 1e-3
HIDDEN_SIZE   = 128
NUM_LAYERS    = 2
DROPOUT       = 0.3


def train_one_epoch(model, loader, criterion, optimizer, device):
    """Run one training epoch. Returns mean loss."""
    model.train()
    total_loss = 0.0
    for X_batch, y_batch in loader:
        X_batch, y_batch = X_batch.to(device), y_batch.to(device)
        optimizer.zero_grad()
        predictions, _ = model(X_batch)
        loss = criterion(predictions, y_batch)
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()
        total_loss += loss.item()
    return total_loss / len(loader)


def evaluate(model, loader, criterion, device):
    """Compute validation loss. Returns mean loss."""
    model.eval()
    total_loss = 0.0
    with torch.no_grad():
        for X_batch, y_batch in loader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)
            predictions, _ = model(X_batch)
            total_loss += criterion(predictions, y_batch).item()
    return total_loss / len(loader)


def save_model(model, model_dir=MODEL_DIR, model_name=MODEL_NAME):
    """Save model state dict. Returns save path."""
    os.makedirs(model_dir, exist_ok=True)
    save_path = os.path.join(model_dir, model_name)
    torch.save(model.state_dict(), save_path)
    return save_path


def train(processed_dir=PROCESSED_DIR, model_dir=MODEL_DIR, model_name=MODEL_NAME,
          seq_len=SEQ_LEN, batch_size=BATCH_SIZE, epochs=EPOCHS, lr=LR,
          hidden_size=HIDDEN_SIZE, num_layers=NUM_LAYERS, dropout=DROPOUT,
          val_split=0.1):
    """Full training pipeline."""
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[train] Using device: {device}")

    full_dataset = MelodyDataset(processed_dir=processed_dir, seq_len=seq_len)
    val_size     = max(1, int(len(full_dataset) * val_split))
    train_size   = len(full_dataset) - val_size
    train_ds, val_ds = random_split(full_dataset, [train_size, val_size])

    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True,  num_workers=0)
    val_loader   = DataLoader(val_ds,   batch_size=batch_size, shuffle=False, num_workers=0)
    print(f"[train] Train: {train_size:,} | Val: {val_size:,} samples")

    model     = build_model(hidden_size=hidden_size, num_layers=num_layers, dropout=dropout).to(device)
    criterion = nn.BCELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="min", factor=0.5, patience=5
    )

    best_val_loss = float("inf")
    for epoch in range(1, epochs + 1):
        train_loss = train_one_epoch(model, train_loader, criterion, optimizer, device)
        val_loss   = evaluate(model, val_loader, criterion, device)
        scheduler.step(val_loss)
        print(f"[train] Epoch {epoch:>3}/{epochs}  train={train_loss:.4f}  val={val_loss:.4f}")
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            path = save_model(model, model_dir, model_name)
            print(f"[train]   -> Best model saved: {path}")

    print(f"[train] Done. Best val_loss={best_val_loss:.4f}")


def parse_args():
    p = argparse.ArgumentParser(description="Train MelodyLSTM")
    p.add_argument("--processed_dir", default=PROCESSED_DIR)
    p.add_argument("--model_dir",     default=MODEL_DIR)
    p.add_argument("--model_name",    default=MODEL_NAME)
    p.add_argument("--seq_len",       type=int,   default=SEQ_LEN)
    p.add_argument("--batch_size",    type=int,   default=BATCH_SIZE)
    p.add_argument("--epochs",        type=int,   default=EPOCHS)
    p.add_argument("--lr",            type=float, default=LR)
    p.add_argument("--hidden_size",   type=int,   default=HIDDEN_SIZE)
    p.add_argument("--num_layers",    type=int,   default=NUM_LAYERS)
    p.add_argument("--dropout",       type=float, default=DROPOUT)
    p.add_argument("--val_split",     type=float, default=0.1)
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    train(
        processed_dir=args.processed_dir, model_dir=args.model_dir,
        model_name=args.model_name, seq_len=args.seq_len,
        batch_size=args.batch_size, epochs=args.epochs, lr=args.lr,
        hidden_size=args.hidden_size, num_layers=args.num_layers,
        dropout=args.dropout, val_split=args.val_split,
    )
