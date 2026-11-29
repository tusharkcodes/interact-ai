import { useState } from "react";

type VoiceProps = {
  title: string;
};

export function Voice({ title }: VoiceProps) {
  const [open, setOpen] = useState(false);
  const [listening, setListening] = useState(false);
  const [status, setStatus] = useState(
    "Tap the mic to start a voice conversation.",
  );

  function toggleListening() {
    if (listening) {
      setListening(false);
      setStatus("Listening stopped. Voice AI will be connected here soon.");
      return;
    }

    setListening(true);
    setStatus("Listening… (demo) Voice AI will be connected here soon.");
  }

  return (
    <div id="interact-ai-voice-widget">
      <button
        id="interact-ai-voice-toggle"
        type="button"
        aria-label="Open voice assistant"
        hidden={open}
        onClick={() => setOpen(true)}
      >
        Voice
      </button>

      <section id="interact-ai-voice-panel" hidden={!open}>
        <header id="interact-ai-voice-header">
          <strong id="interact-ai-voice-title">{title}</strong>
          <button
            id="interact-ai-voice-close"
            type="button"
            aria-label="Close voice assistant"
            onClick={() => {
              setOpen(false);
              setListening(false);
              setStatus("Tap the mic to start a voice conversation.");
            }}
          >
            ×
          </button>
        </header>

        <div id="interact-ai-voice-body">
          <p id="interact-ai-voice-status" aria-live="polite">
            {status}
          </p>

          <button
            id="interact-ai-voice-mic"
            type="button"
            aria-pressed={listening}
            aria-label={listening ? "Stop listening" : "Start listening"}
            className={listening ? "is-listening" : undefined}
            onClick={toggleListening}
          >
            {listening ? "Stop" : "Mic"}
          </button>
        </div>
      </section>
    </div>
  );
}
