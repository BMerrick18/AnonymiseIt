import { useEffect, useState } from "react";
import type { Engine } from "./engine";

type AppProps = {
  engine: Engine;
};

const ENGINE_UNAVAILABLE_MESSAGE =
  "Python 3.12 is missing, or the engine could not start.";

// True when the paste has at least one non-whitespace character.
function pasteHasText(paste: string): boolean {
  return paste.trim().length > 0;
}

// Draws the AnonymiseIt window.
export function App({ engine }: AppProps) {
  const [paste, setPaste] = useState("");
  const [engineReady, setEngineReady] = useState(false);
  const [startError, setStartError] = useState<string | null>(null);
  const [tooLongMessage, setTooLongMessage] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    // Starts the engine and records whether Anonymise may run.
    async function startEngine() {
      try {
        const result = await engine.start();
        if (cancelled) {
          return;
        }
        if (result.status === "ready") {
          setEngineReady(true);
          setStartError(null);
          return;
        }
        setEngineReady(false);
        if (result.status === "engine_unavailable") {
          setStartError(result.message);
          return;
        }
        setStartError("The tokenizer is missing.");
      } catch {
        if (!cancelled) {
          setEngineReady(false);
          setStartError(ENGINE_UNAVAILABLE_MESSAGE);
        }
      }
    }

    void startEngine();
    return () => {
      cancelled = true;
    };
  }, [engine]);

  const anonymiseEnabled = engineReady && pasteHasText(paste);

  // Counts tokens for the current paste and rejects it when it is over the limit.
  async function anonymisePaste() {
    try {
      const result = await engine.anonymise(paste);
      if (result.status === "failed") {
        return;
      }
      if (result.status === "too_long") {
        setTooLongMessage(
          `This paste is ${result.tokenCount} tokens. The limit is ${result.tokenLimit} tokens.`,
        );
        return;
      }
      setTooLongMessage(null);
    } catch {
      return;
    }
  }

  return (
    <main>
      {startError ? <p role="alert">{startError}</p> : null}
      {tooLongMessage ? <p role="alert">{tooLongMessage}</p> : null}
      <label htmlFor="paste-box">Paste</label>
      <p>2048 tokens, approximately 7,000 characters</p>
      <textarea
        id="paste-box"
        value={paste}
        onChange={(event) => setPaste(event.target.value)}
      />
      <button
        type="button"
        disabled={!anonymiseEnabled}
        onClick={() => {
          void anonymisePaste();
        }}
      >
        Anonymise
      </button>

      <label htmlFor="result-box">Result</label>
      <textarea id="result-box" readOnly />
      <button type="button">Switch style</button>
      <label>
        <input type="checkbox" />
        I have checked the redaction
      </label>
      <button type="button" disabled>
        Copy
      </button>
    </main>
  );
}
