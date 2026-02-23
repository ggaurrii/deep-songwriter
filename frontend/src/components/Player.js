import React, { useEffect, useRef, useState } from "react";

/**
 * Player component - Audio waveform with play/pause using WaveSurfer.js
 * Fixed: AbortError caused by React StrictMode double-mounting
 */
export default function Player({ audioUrl, waveColor = "#e8b84b" }) {
  const containerRef  = useRef(null);
  const wsRef         = useRef(null);
  const mountedRef    = useRef(false);
  const [playing,     setPlaying]     = useState(false);
  const [ready,       setReady]       = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration,    setDuration]    = useState(0);

  useEffect(() => {
    // Prevent double-mount in React StrictMode
    if (mountedRef.current) return;
    mountedRef.current = true;

    if (!containerRef.current || !audioUrl) return;

    let ws = null;

    const initWave = async () => {
      try {
        const WaveSurfer = (await import("wavesurfer.js")).default;

        ws = WaveSurfer.create({
          container    : containerRef.current,
          waveColor    : waveColor + "66",
          progressColor: waveColor,
          cursorColor  : waveColor + "99",
          cursorWidth  : 2,
          barWidth     : 2,
          barGap       : 1,
          barRadius    : 2,
          height       : 64,
          normalize    : true,
        });

        wsRef.current = ws;

        ws.on("ready",        () => { setReady(true); setDuration(ws.getDuration()); });
        ws.on("play",         () => setPlaying(true));
        ws.on("pause",        () => setPlaying(false));
        ws.on("finish",       () => setPlaying(false));
        ws.on("audioprocess", () => setCurrentTime(ws.getCurrentTime()));

        await ws.load(audioUrl);
      } catch (err) {
        // Ignore AbortError from cleanup race condition
        if (err.name !== "AbortError") {
          console.error("WaveSurfer error:", err);
        }
      }
    };

    initWave();

    return () => {
      mountedRef.current = false;
      if (wsRef.current) {
        try { wsRef.current.destroy(); } catch (_) {}
        wsRef.current = null;
      }
    };
  }, [audioUrl, waveColor]);

  const togglePlay = () => {
    if (!wsRef.current || !ready) return;
    wsRef.current.playPause();
  };

  const handleDownload = () => {
    const a = document.createElement("a");
    a.href = audioUrl;
    a.download = "deep_songwriter_melody.mid";
    a.click();
  };

  const fmt = (s) => {
    const m = Math.floor(s / 60);
    const sec = Math.floor(s % 60);
    return `${m}:${sec.toString().padStart(2, "0")}`;
  };

  const progress = duration > 0 ? (currentTime / duration) * 100 : 0;

  return (
    <div className="rounded-xl p-5 space-y-4"
         style={{ background: "#1a1a2e", border: `1px solid ${waveColor}22` }}>

      {/* Waveform */}
      <div ref={containerRef} className="w-full cursor-pointer"
           style={{ minHeight: "64px" }} />

      {/* Progress bar */}
      <div className="h-0.5 w-full rounded-full overflow-hidden"
           style={{ background: "#e8e8f012" }}>
        <div className="h-full rounded-full transition-all duration-100"
             style={{ width: `${progress}%`, background: waveColor }} />
      </div>

      {/* Time */}
      <div className="flex justify-between text-xs font-mono"
           style={{ color: "#e8e8f044" }}>
        <span>{fmt(currentTime)}</span>
        <span>{fmt(duration)}</span>
      </div>

      {/* Buttons */}
      <div className="flex items-center justify-between">
        <button
          onClick={togglePlay}
          disabled={!ready}
          className="flex items-center gap-3 px-5 py-2.5 rounded-xl text-sm font-medium transition-all duration-200"
          style={{
            background: ready ? waveColor : "#252540",
            color     : ready ? "#080810" : "#e8e8f033",
            cursor    : ready ? "pointer" : "not-allowed",
            fontWeight: 600,
            boxShadow : ready ? `0 2px 16px ${waveColor}44` : "none",
          }}
        >
          {!ready ? (
            <>
              <svg className="animate-spin w-4 h-4" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10"
                        stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor"
                      d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
              </svg>
              Loading...
            </>
          ) : playing ? (
            <>
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                <rect x="6" y="4" width="4" height="16" rx="1" />
                <rect x="14" y="4" width="4" height="16" rx="1" />
              </svg>
              Pause
            </>
          ) : (
            <>
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
                <path d="M8 5v14l11-7z" />
              </svg>
              Play
            </>
          )}
        </button>

        <button
          onClick={handleDownload}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl text-xs font-mono transition-all duration-200"
          style={{
            background: "#e8e8f008",
            border    : `1px solid ${waveColor}22`,
            color     : waveColor,
            cursor    : "pointer",
          }}
          onMouseEnter={e => e.currentTarget.style.background = waveColor + "18"}
          onMouseLeave={e => e.currentTarget.style.background = "#e8e8f008"}
        >
          <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24"
               stroke="currentColor" strokeWidth="2">
            <path strokeLinecap="round" strokeLinejoin="round"
                  d="M4 16v2a2 2 0 002 2h12a2 2 0 002-2v-2M7 10l5 5 5-5M12 15V3" />
          </svg>
          .mid
        </button>
      </div>

      {ready && (
        <p className="text-xs font-mono text-center" style={{ color: "#e8e8f022" }}>
          MIDI file · open in MuseScore for sheet music
        </p>
      )}
    </div>
  );
}
