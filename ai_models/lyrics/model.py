"""
lyrics/model.py - Placeholder for Lyrics Generation Transformer model.

PLANNED: GPT-2 style decoder-only Transformer
    - Tokenizer : BPE (HuggingFace tokenizers)
    - Layers    : 6 Transformer decoder blocks
    - Attention : 8 heads, hidden_dim=512
    - Output    : next-token logits over vocab
"""

import torch
import torch.nn as nn


class LyricsTransformer(nn.Module):
    """Placeholder Transformer for lyrics generation."""

    def __init__(self, vocab_size=50257, hidden_dim=512,
                 num_layers=6, num_heads=8, max_seq_len=512, dropout=0.1):
        super().__init__()
        self.hidden_dim      = hidden_dim
        self.token_embedding = nn.Embedding(vocab_size, hidden_dim)
        self.pos_embedding   = nn.Embedding(max_seq_len, hidden_dim)
        decoder_layer        = nn.TransformerDecoderLayer(
            d_model=hidden_dim, nhead=num_heads,
            dim_feedforward=hidden_dim * 4, dropout=dropout, batch_first=True
        )
        self.transformer  = nn.TransformerDecoder(decoder_layer, num_layers=num_layers)
        self.output_proj  = nn.Linear(hidden_dim, vocab_size)
        self.output_proj.weight = self.token_embedding.weight   # weight tying

    def forward(self, input_ids, memory=None):
        batch, seq_len = input_ids.shape
        positions = torch.arange(seq_len, device=input_ids.device).unsqueeze(0)
        x = self.token_embedding(input_ids) + self.pos_embedding(positions)
        causal_mask = nn.Transformer.generate_square_subsequent_mask(
            seq_len, device=input_ids.device
        )
        if memory is None:
            memory = torch.zeros(batch, 1, self.hidden_dim, device=input_ids.device)
        x = self.transformer(tgt=x, memory=memory, tgt_mask=causal_mask)
        return self.output_proj(x)


def build_lyrics_model(**kwargs):
    model  = LyricsTransformer(**kwargs)
    params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"[lyrics/model] LyricsTransformer - {params:,} parameters (placeholder)")
    return model
