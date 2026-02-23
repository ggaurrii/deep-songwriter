import React, { useState, useRef } from "react";
import Controls from "../components/Controls";
import Player from "../components/Player";
import axios from "axios";

const API_URL = "http://127.0.0.1:8000/api/generate-music";

// ── Emotion to visual color map ───────────────────────────────────────────────
const EMOTION_COLORS = {
  happy:    { wave: "#e8b84b", bg: "rgba(232,184,75,0.08)"  },
  sad:      { wave: "#6b8cff", bg: "rgba(107,140,255,0.08)" },
  angry:    { wave: "#ff6b35", bg: "rgba(255,107,53,0.08)"  },
  peaceful: { wave: "#5ecca8", bg: "rgba(94,204,168,0.08)"  },
  neutral:  { wave: "#a78bfa", bg: "rgba(167,139,250,0.08)" },
};

export default function Home() {
  // ── State ──────────────────────────────────────────────────────────────────
  const [prompt,    setPrompt]    = useState("");
  const [emotion,   setEmotion]   = useState("happy");
  const [steps,     setSteps]     = useState(200);
  const [loading,   setLoading]   = useState(false);
  const [audioUrl,  setAudioUrl]  = useState(null);
  const [error,     setError]     = useState(null);
  const [metadata,  setMetadata]  = useState(null);
  const blobRef = useRef(null);

  // ── API call ───────────────────────────────────────────────────────────────
  const handleGenerate = async () => {
    setLoading(true);
    setError(null);
    setAudioUrl(null);
    setMetadata(null);

    // Revoke old blob URL to free memory
    if (blobRef.current) {
      URL.revokeObjectURL(blobRef.current);
      blobRef.current = null;
    }

    try {
      const response = await axios.post(
        API_URL,
        { prompt, emotion, steps },
        { responseType: "blob" }   // receive binary MIDI file
      );

      // Create a local URL for the blob
      const blob    = new Blob([response.data], { type: "audio/midi" });
      const url     = URL.createObjectURL(blob);
      blobRef.current = url;
      setAudioUrl(url);

      // Read metadata from response headers
      setMetadata({
        duration : response.headers["x-duration-seconds"] || "~25",
        notes    : response.headers["x-note-count"]       || "—",
        emotion  : response.headers["x-emotion"]          || emotion,
      });

    } catch (err) {
      console.error("Generation error:", err);
      if (err.response?.status === 404) {
        setError("Model not found. Make sure you trained the AI model first.");
      } else if (err.code === "ERR_NETWORK") {
        setError("Cannot reach the backend. Is the FastAPI server running? (python -m uvicorn backend.main:app --reload)");
      } else {
        setError(err.response?.data?.detail || "Something went wrong. Please try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  const colors = EMOTION_COLORS[emotion] || EMOTION_COLORS.neutral;

  // ── Render ─────────────────────────────────────────────────────────────────
  return (
    <div className="min-h-screen relative overflow-hidden flex flex-col items-center justify-center px-4 py-16"
         style={{ background: "radial-gradient(ellipse at 50% 0%, #1a1a2e 0%, #080810 60%)" }}>

      {/* Decorative orbs */}
      <div className="absolute top-0 left-1/4 w-96 h-96 rounded-full opacity-10 blur-3xl pointer-events-none"
           style={{ background: colors.wave, transition: "background 0.8s ease" }} />
      <div className="absolute bottom-0 right-1/4 w-64 h-64 rounded-full opacity-10 blur-3xl pointer-events-none"
           style={{ background: "#ff6b35" }} />

      {/* ── Header ── */}
      <header className="text-center mb-12 fade-up delay-1 relative z-10">
        {/* Vinyl record icon */}
        <div className="inline-flex items-center justify-center w-16 h-16 rounded-full mb-6 relative"
             style={{ background: "conic-gradient(#e8b84b, #ff6b35, #e8b84b 60%, #1a1a2e 60%)" }}>
          <div className="w-10 h-10 rounded-full bg-ink-900 flex items-center justify-center"
               style={{ background: "#0f0f1a" }}>
            <div className="w-2 h-2 rounded-full" style={{ background: "#e8b84b" }} />
          </div>
        </div>

        <h1 className="text-5xl md:text-6xl font-display font-bold tracking-tight"
            style={{ color: "#f0ece4", letterSpacing: "-0.02em" }}>
          Deep Songwriter
        </h1>
        <p className="mt-3 text-sm font-mono tracking-widest uppercase"
           style={{ color: "#e8b84b99", letterSpacing: "0.2em" }}>
          AI Music Generator
        </p>
        <div className="mt-4 h-px w-24 mx-auto opacity-30"
             style={{ background: "linear-gradient(to right, transparent, #e8b84b, transparent)" }} />
      </header>

      {/* ── Main card ── */}
      <main className="w-full max-w-xl relative z-10 fade-up delay-2">
        <div className="gradient-border rounded-2xl p-8"
             style={{ background: "#0f0f1a" }}>

          {/* Controls */}
          <Controls
            prompt={prompt}       setPrompt={setPrompt}
            emotion={emotion}     setEmotion={setEmotion}
            steps={steps}         setSteps={setSteps}
            loading={loading}     onGenerate={handleGenerate}
            colors={colors}
          />

          {/* Error */}
          {error && (
            <div className="mt-6 px-4 py-3 rounded-xl text-sm fade-up"
                 style={{ background: "#ff6b3520", border: "1px solid #ff6b3544", color: "#ff9970" }}>
              ⚠ {error}
            </div>
          )}

          {/* Loading state */}
          {loading && (
            <div className="mt-8 flex flex-col items-center gap-4 fade-up">
              <div className="flex gap-1.5">
                {[0,1,2,3,4].map(i => (
                  <div key={i}
                       className="w-1 rounded-full"
                       style={{
                         height: "32px",
                         background: colors.wave,
                         animation: `bounce 1s ease-in-out ${i * 0.12}s infinite alternate`,
                       }} />
                ))}
              </div>
              <p className="text-sm font-mono" style={{ color: "#e8e8f044" }}>
                Composing your melody...
              </p>
              <style>{`
                @keyframes bounce {
                  from { transform: scaleY(0.3); opacity: 0.5; }
                  to   { transform: scaleY(1);   opacity: 1;   }
                }
              `}</style>
            </div>
          )}

          {/* Player */}
          {audioUrl && !loading && (
            <div className="mt-8 fade-up">
              {/* Metadata badges */}
              {metadata && (
                <div className="flex gap-3 mb-4 flex-wrap">
                  {[
                    { label: "emotion", value: metadata.emotion },
                    { label: "duration", value: `${parseFloat(metadata.duration).toFixed(1)}s` },
                    { label: "notes", value: metadata.notes },
                  ].map(({ label, value }) => (
                    <div key={label}
                         className="px-3 py-1 rounded-full text-xs font-mono"
                         style={{ background: colors.bg, border: `1px solid ${colors.wave}33`, color: colors.wave }}>
                      {label}: <span className="font-medium">{value}</span>
                    </div>
                  ))}
                </div>
              )}

              <Player audioUrl={audioUrl} waveColor={colors.wave} />
            </div>
          )}
        </div>
      </main>

    </div>
  );
}
