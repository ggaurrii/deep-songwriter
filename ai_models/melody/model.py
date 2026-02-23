"""
model.py - LSTM-based melody generation model.

Architecture:
    Input  : (batch, seq_len, 128)
    LSTM   : 2 layers, hidden_size=128
    Output : (batch, 128) with Sigmoid activation
    Loss   : Binary Cross Entropy (BCE)
"""

import torch
import torch.nn as nn


class MelodyLSTM(nn.Module):
    """Two-layer LSTM that predicts the next piano-roll timestep."""

    def __init__(self, input_size=128, hidden_size=128, num_layers=2, dropout=0.3):
        super().__init__()
        self.input_size  = input_size
        self.hidden_size = hidden_size
        self.num_layers  = num_layers

        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0,
        )
        self.fc      = nn.Linear(hidden_size, input_size)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x, hidden=None):
        """
        x      : (batch, seq_len, 128)
        Returns: out (batch, 128), hidden
        """
        lstm_out, hidden = self.lstm(x, hidden)
        last_step = lstm_out[:, -1, :]
        out = self.sigmoid(self.fc(last_step))
        return out, hidden

    def init_hidden(self, batch_size, device):
        """Return zero-initialised (h_0, c_0)."""
        h0 = torch.zeros(self.num_layers, batch_size, self.hidden_size, device=device)
        c0 = torch.zeros(self.num_layers, batch_size, self.hidden_size, device=device)
        return h0, c0


def build_model(input_size=128, hidden_size=128, num_layers=2, dropout=0.3):
    """Factory function - returns a ready-to-train MelodyLSTM."""
    model = MelodyLSTM(input_size, hidden_size, num_layers, dropout)
    params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"[model] MelodyLSTM - {params:,} trainable parameters")
    return model


if __name__ == "__main__":
    import torch
    model = build_model()
    x = torch.rand(4, 16, 128)
    out, _ = model(x)
    print(f"Output shape: {out.shape}")   # expected: (4, 128)
