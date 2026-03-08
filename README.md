# 🎵 Deep Songwriter — Phase 1: Lyrics Generation Model

Fine-tuning GPT-2 Medium to generate structured, emotion-controlled song lyrics.

---

## 🚀 Quick Start (Google Colab — Free T4)

1. Open **`Phase1_Lyrics_Model.ipynb`** in Google Colab
2. **Runtime → Change runtime type → T4 GPU**
3. Run all cells top-to-bottom (**Ctrl+F9**)
4. After Cell 1 installs packages and Colab restarts → skip Cell 1, run from Cell 2

**Training time:** ~20–40 min (sample data) | ~6–8 hrs (50k Kaggle songs)

---

## 📁 Files

| File | Purpose |
|------|---------|
| `Phase1_Lyrics_Model.ipynb` | **Main notebook — use this in Colab** |
| `Phase1_Lyrics_Model_Colab.py` | Same code as plain Python (for reference) |
| `requirements.txt` | Package versions |
| `README.md` | This file |

---

## 🧠 What This Phase Builds

```
Input:  theme="lost in a city at night", genre="indie", emotion="melancholic"
        ↓
   [GPT-2 Medium — fine-tuned on lyrics]
        ↓
Output: [Verse]
        Walking down an empty street at night
        The city lights blur in the falling rain
        Every window glows with borrowed light
        But none of them can ease this quiet pain

        [Chorus]
        I'm lost in all these streets I used to know
        ...
```

---

## 🏗️ Architecture

```
                    ┌─────────────────────────────┐
  Prompt            │  CONDITIONING PREFIX         │
  "genre:indie      │  "genre:indie emotion:sad"   │
   emotion:sad"  ──▶│  + <verse> + theme words     │
                    └──────────────┬──────────────┘
                                   │ tokenize
                                   ▼
                    ┌─────────────────────────────┐
                    │  GPT-2 MEDIUM (345M params)  │
                    │  ┌─────────────────────────┐ │
                    │  │ 24 Transformer layers   │ │
                    │  │ 16 attention heads      │ │
                    │  │ 1024 hidden dim         │ │
                    │  │ Extended vocab (+9 toks)│ │
                    │  └─────────────────────────┘ │
                    └──────────────┬──────────────┘
                                   │ autoregressive generation
                                   ▼
                    ┌─────────────────────────────┐
                    │  POST-PROCESSING             │
                    │  <verse> → [Verse]           │
                    │  <chorus> → [Chorus]         │
                    │  <|endofsong|> → stop        │
                    └─────────────────────────────┘
                                   │
                                   ▼
                         Formatted Song Lyrics
```

---

## 📊 Evaluation Metrics

| Metric | What it measures | Good score |
|--------|-----------------|------------|
| Perplexity | How well model predicts lyrics | < 30 |
| Rhyme Score | % of line-pairs that rhyme | > 0.3 |
| Syllable Consistency | Even rhythm across lines | > 0.7 |
| Unique Word Ratio | Vocabulary diversity | > 0.4 |

---

## 🎛️ Key Configuration (Cell 3)

```python
CONFIG = {
    'base_model': 'gpt2-medium',     # change to 'gpt2-large' on Colab Pro
    'num_epochs': 5,                  # increase to 8-10 for better results
    'batch_size': 2,                  # reduce to 1 if OOM error
    'learning_rate': 5e-5,
    'temperature': 0.85,              # lower = safer, higher = creative
    'repetition_penalty': 1.3,        # increase if output gets repetitive
}
```

---

## 📈 Improving Results

| Action | Impact | Effort |
|--------|--------|--------|
| Add 50k Kaggle songs (Cell 5B) | 🔴 Huge | Medium |
| Train 8–10 epochs | 🟡 Good | None |
| Use `gpt2-large` (Colab Pro) | 🟡 Good | Low |
| Lower temperature (0.7) | 🟢 Safer outputs | None |
| Add W&B logging | 🟢 Better tracking | Low |

---

## 🗃️ Data Sources

| Dataset | Songs | Quality | License |
|---------|-------|---------|---------|
| Built-in sample (this repo) | 12 | High | MIT |
| [Kaggle Song Lyrics](https://www.kaggle.com/datasets/nikhilnayak123/5-million-song-lyrics-dataset) | 5M | Medium | Research |
| Genius API (lyricsgenius) | Unlimited | High | Research only |

---

## ❌ Common Mistakes

1. **Not changing runtime to GPU** → Training will take 20x longer on CPU
2. **Skipping Cell 1 re-run after restart** → Import errors
3. **OOM error** → Reduce `batch_size` from 2 to 1 in CONFIG
4. **Repetitive output** → Increase `repetition_penalty` to 1.5
5. **Incoherent output** → Add more training data (Cell 5B Kaggle dataset)

---

## ➡️ Next Phase

**Phase 2: Melody Generation (MIDI Transformer)**
- Build a custom Transformer that generates MIDI note sequences
- Learn to produce melodies that match emotion and genre
- Convert MIDI → audio using FluidSynth + pydub
