import React from "react";

// Available emotions with labels and emoji
const EMOTIONS = [
  { value: "happy",    label: "Happy",    emoji: "☀" },
  { value: "sad",      label: "Sad",      emoji: "🌧" },
  { value: "angry",    label: "Angry",    emoji: "⚡" },
  { value: "peaceful", label: "Peaceful", emoji: "🌿" },
  { value: "neutral",  label: "Neutral",  emoji: "◎" },
];

/**
 * Controls component
 * Renders: prompt input, emotion selector, steps slider, generate button
 */
export default function Controls({
  prompt, setPrompt,
  emotion, setEmotion,
  steps, setSteps,
  loading, onGenerate,
  colors,
}) {

  return (
    <div className="space-y-6">

      {/* ── Prompt input ── */}
      <div>
        <label className="block text-xs font-mono uppercase tracking-widest mb-2"
               style={{ color: "#e8e8f066", letterSpacing: "0.15em" }}>
          Theme / Prompt
        </label>
        <input
          type="text"
          value={prompt}
          onChange={e => setPrompt(e.target.value)}
          placeholder="e.g. rainy night in the city..."
          className="w-full px-4 py-3 rounded-xl text-sm outline-none transition-all duration-300"
          style={{
            background: "#1a1a2e",
            border: `1px solid #e8e8f018`,
            color: "#e8e8f0",
            fontFamily: "'DM Sans', sans-serif",
          }}
          onFocus={e => e.target.style.borderColor = colors.wave + "66"}
          onBlur={e  => e.target.style.borderColor = "#e8e8f018"}
          disabled={loading}
        />
      </div>

      {/* ── Emotion selector ── */}
      <div>
        <label className="block text-xs font-mono uppercase tracking-widest mb-3"
               style={{ color: "#e8e8f066", letterSpacing: "0.15em" }}>
          Emotion
        </label>
        <div className="grid grid-cols-5 gap-2">
          {EMOTIONS.map(({ value, label, emoji }) => {
            const active = emotion === value;
            return (
              <button
                key={value}
                onClick={() => setEmotion(value)}
                disabled={loading}
                className="flex flex-col items-center gap-1.5 py-3 px-1 rounded-xl text-xs font-medium transition-all duration-200"
                style={{
                  background  : active ? colors.bg      : "#1a1a2e",
                  border      : `1px solid ${active ? colors.wave + "55" : "#e8e8f012"}`,
                  color       : active ? colors.wave    : "#e8e8f055",
                  transform   : active ? "scale(1.04)"  : "scale(1)",
                  cursor      : loading ? "not-allowed" : "pointer",
                }}
              >
                <span className="text-base">{emoji}</span>
                <span>{label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* ── Steps slider ── */}
      <div>
        <div className="flex justify-between items-center mb-2">
          <label className="text-xs font-mono uppercase tracking-widest"
                 style={{ color: "#e8e8f066", letterSpacing: "0.15em" }}>
            Length
          </label>
          <span className="text-xs font-mono" style={{ color: colors.wave }}>
            {steps} steps · ~{(steps / 8).toFixed(0)}s
          </span>
        </div>
        <input
          type="range"
          min={50} max={500} step={50}
          value={steps}
          onChange={e => setSteps(Number(e.target.value))}
          disabled={loading}
          className="w-full h-1 rounded-full appearance-none cursor-pointer"
          style={{
            background: `linear-gradient(to right, ${colors.wave} 0%, ${colors.wave} ${((steps - 50) / 450) * 100}%, #1a1a2e ${((steps - 50) / 450) * 100}%, #1a1a2e 100%)`,
            accentColor: colors.wave,
          }}
        />
        <div className="flex justify-between mt-1">
          <span className="text-xs font-mono" style={{ color: "#e8e8f022" }}>50</span>
          <span className="text-xs font-mono" style={{ color: "#e8e8f022" }}>500</span>
        </div>
      </div>

      {/* ── Generate button ── */}
      <button
        onClick={onGenerate}
        disabled={loading}
        className="w-full py-4 rounded-xl font-medium text-sm tracking-wide transition-all duration-300 relative overflow-hidden"
        style={{
          background: loading
            ? "#1a1a2e"
            : `linear-gradient(135deg, ${colors.wave}, #ff6b35)`,
          color  : loading ? "#e8e8f033" : "#080810",
          cursor : loading ? "not-allowed" : "pointer",
          fontFamily: "'DM Sans', sans-serif",
          fontWeight: 600,
          letterSpacing: "0.05em",
          boxShadow: loading ? "none" : `0 4px 24px ${colors.wave}44`,
        }}
      >
        {loading ? (
          <span className="flex items-center justify-center gap-2">
            <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10"
                      stroke="currentColor" strokeWidth="4" />
              <path className="opacity-75" fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
            Generating...
          </span>
        ) : (
          "Generate Music ♪"
        )}
      </button>
    </div>
  );
}
