Deep Songwriter — AI Music & Lyrics Generator
A full-stack AI application that uses deep learning to generate original music melodies. Built with a PyTorch LSTM neural network, FastAPI backend, and React frontend with real-time audio waveform playback.

Architecture
┌──────────────────────────────────────────────────────────┐
│                    React Frontend                        │
│           (React 18 · Tailwind CSS · WaveSurfer.js)      │
│                                                          │
│   ┌──────────────┐  ┌────────────────┐  ┌─────────────┐  │
│   │   Controls   │  │    Player      │  │   Home      │  │
│   │  (Prompt +   │  │  (Waveform +   │  │  (API Call  │  │
│   │   Emotion)   │  │   Play/Pause)  │  │  + State)   │  │
│   └──────┬───────┘  └───────┬────────┘  └──────┬──────┘  │
│          └──────────────────┴───────────────────┘        │
│                     axios POST /api/generate-music        │
└─────────────────────────────┬────────────────────────────┘
                              │  HTTP POST
                              ▼
┌──────────────────────────────────────────────────────────┐
│                   FastAPI Backend                        │
│              (Python · Uvicorn · PyTorch)                │
│                                                          │
│   ┌──────────────────────────────────────────────────┐   │
│   │              routes/music.py                     │   │
│   │         POST /api/generate-music                 │   │
│   └───────────────────┬──────────────────────────────┘   │
│                       │                                  │
│   ┌───────────────────▼──────────────────────────────┐   │
│   │           services/melody_service.py             │   │
│   │   Load Model · Select Seed · Map Emotion         │   │
│   └───────────────────┬──────────────────────────────┘   │
│                       │                                  │
│   ┌───────────────────▼──────────────────────────────┐   │
│   │              ai_models/melody/                   │   │
│   │   preprocess → dataset → LSTM → generate → WAV  │   │
│   └──────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────┘

ML Model
ComponentDetailArchitecture2-layer LSTMInputPiano roll (128 notes × 16 timesteps)Hidden size128 units per layerOutputNext timestep probabilities (128 notes)LossBinary Cross Entropy (BCE)OptimizerAdam with ReduceLROnPlateau schedulerTraining resultLoss: 0.166 → 0.029 (82% improvement over 50 epochs)Audio synthesisSine wave + ADSR envelope (no external dependencies)

Prerequisites

Python 3.11+
Node.js 18+
pip


Quick Start
1. Clone the repository
bashgit clone https://github.com/ggaurrii/deep-songwriter.git
cd deep-songwriter
2. Install Python dependencies
bashpip install -r requirements.txt
3. Add MIDI training data
Download .mid files from bitmidi.com and place them in:
data/raw/midi/
4. Train the AI model
bash# Preprocess MIDI files into piano rolls
python -m ai_models.melody.preprocess

# Train the LSTM model (takes 10-30 minutes)
python -m ai_models.melody.train

# Test generation
python -m ai_models.melody.generate
5. Start the backend
bashpython -m uvicorn backend.main:app --reload
Backend runs at http://localhost:8000
Interactive API docs at http://localhost:8000/docs
6. Start the frontend
bashcd frontend
npm install --legacy-peer-deps
npm start
Frontend runs at http://localhost:3000

Docker Deployment
Run everything with a single command:
bashdocker-compose -f docker/docker-compose.yml up --build
ServicePortDescriptionbackend8000FastAPI ML backendfrontend3000React application

API Endpoints
POST /api/generate-music    Generate a melody (returns WAV file)
GET  /api/generate-music/info   Model info and status
GET  /                      Health check
GET  /docs                  Interactive API documentation
Request body
json{
  "prompt": "rainy night in the city",
  "emotion": "sad",
  "steps": 200,
  "temperature": 0.9
}
Response
Returns a .wav audio file with metadata headers:
X-Duration-Seconds: 25.0
X-Note-Count: 237
X-Emotion: sad

Emotion Parameters
EmotionTempoTemperatureStylehappy140 BPM1.2Fast, energeticsad70 BPM0.7Slow, melancholicangry160 BPM1.5Very fast, intensepeaceful80 BPM0.6Slow, calmneutral120 BPM1.0Balanced

Project Structure
deep-songwriter/
├── ai_models/                  # Core AI pipeline
│   ├── melody/
│   │   ├── preprocess.py       # MIDI → piano roll → .npy
│   │   ├── dataset.py          # Sliding window sequences
│   │   ├── model.py            # 2-layer LSTM (PyTorch)
│   │   ├── train.py            # Training loop + BCE loss
│   │   ├── generate.py         # Autoregressive generation
│   │   └── utils.py            # Piano roll → MIDI/WAV
│   └── lyrics/                 # Placeholder (future)
│       ├── model.py
│       ├── train.py
│       └── generate.py
├── backend/                    # FastAPI server
│   ├── main.py                 # App init + CORS
│   ├── routes/
│   │   └── music.py            # POST /api/generate-music
│   └── services/
│       ├── melody_service.py   # Generation business logic
│       └── lyrics_service.py   # Placeholder
├── frontend/                   # React app
│   └── src/
│       ├── pages/
│       │   └── Home.js         # Main page + API calls
│       └── components/
│           ├── Controls.js     # Prompt + emotion + slider
│           └── Player.js       # WaveSurfer waveform player
├── data/
│   ├── raw/midi/               # Input MIDI training files
│   ├── processed/              # Preprocessed .npy arrays
│   ├── models/                 # Trained model weights (.pt)
│   └── generated/              # Output WAV + MIDI files
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   ├── docker-compose.yml
│   └── nginx.conf
└── requirements.txt

Tech Stack
LayerTechnologyPurposeAI ModelPyTorchLSTM neural networkMusic ProcessingPrettyMIDIMIDI file parsingAudio SynthesisNumPy + WavePiano roll to WAVBackendFastAPIREST API serverServerUvicornASGI web serverFrontendReact 18UI frameworkStylingTailwind CSSUtility-first CSSAudio PlayerWaveSurfer.jsWaveform visualizationHTTP ClientAxiosAPI callsDeploymentDocker + nginxContainerization

Training Results
Epoch   1/50  train=0.1659  val=0.0841
Epoch  10/50  train=0.0832  val=0.0825
Epoch  25/50  train=0.0610  val=0.0595
Epoch  50/50  train=0.0287  val=0.0290  ← best model saved
Trained on 9 MIDI files · 7,664 sequences · 280,704 parameters

Roadmap

 LSTM melody generation
 FastAPI backend
 React frontend with waveform player
 Emotion-based generation
 Docker deployment
 Lyrics generation (Transformer model)
 Prompt conditioning for melody
 Cloud deployment (AWS / Render)
 User accounts and melody history


License
MIT License — feel free to use this project for learning and portfolio purposes.
