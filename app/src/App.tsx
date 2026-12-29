import { useEffect, useRef, useState } from "react";
import type { Engine, Replacement } from "./engine";

type AppProps = {
  engine: Engine;
};

const ENGINE_UNAVAILABLE_MESSAGE =
  "Python 3.12 is missing, or the engine could not start.";
const MODEL_MISSING_MESSAGE = "The identifier model is missing.";
const WORKING_MESSAGE = "Anonymise is working.";
const ANONYMISE_FAILED_MESSAGE = "The engine could not anonymise this paste.";

// True when the paste has at least one non-whitespace character.
function pasteHasText(paste: string): boolean {
  return paste.trim().length > 0;
}

// Draws the AnonymiseIt window.
export function App({ engine }: AppProps) {
  const [paste, setPaste] = useState("");
  const [engineReady, setEngineReady] = useState(false);
  const [startError, setStartError] = useState<string | null>(null);
  const [modelMissing, setModelMissing] = useState(false);
  const [tooLongMessage, setTooLongMessage] = useState<string | null>(null);
  const [resultText, setResultText] = useState("");
  const replacementsRef = useRef<Replacement[]>([]);
  const [anonymiseRunning, setAnonymiseRunning] = useState(false);
  const [runError, setRunError] = useState<string | null>(null);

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
          setModelMissing(result.model === "missing");
          return;
        }
        setEngineReady(false);
        setModelMissing(false);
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

  const anonymiseEnabled =
    engineReady && pasteHasText(paste) && !anonymiseRunning;

  // Updates the paste and drops the last anonymise result when the paste changes.
  function changePaste(nextPaste: string) {
    setPaste(nextPaste);
    setResultText("");
    replacementsRef.current = [];
  }

  // Anonymises the current paste, or shows why that run could not finish.
  async function anonymisePaste() {
    setAnonymiseRunning(true);
    setRunError(null);
    try {
      const result = await engine.anonymise(paste);
      if (result.status === "failed") {
        setRunError(result.message);
        return;
      }
      setTooLongMessage(null);
      if (result.status === "too_long") {
        setTooLongMessage(
          `This paste is ${result.tokenCount} tokens. The limit is ${result.tokenLimit} tokens.`,
        );
        return;
      }
      if (result.status === "anonymised") {
        setResultText(result.text);
        replacementsRef.current = result.replacements;
      }
    } catch {
      setRunError(ANONYMISE_FAILED_MESSAGE);
    } finally {
      setAnonymiseRunning(false);
    }
  }

  return (
    <main>
      {startError ? <p role="alert">{startError}</p> : null}
      {modelMissing ? <p role="alert">{MODEL_MISSING_MESSAGE}</p> : null}
      {tooLongMessage ? <p role="alert">{tooLongMessage}</p> : null}
      {anonymiseRunning ? <p>{WORKING_MESSAGE}</p> : null}
      {runError ? <p role="alert">{runError}</p> : null}
      <label htmlFor="paste-box">Paste</label>
      <p>2048 tokens, approximately 7,000 characters</p>
      <textarea
        id="paste-box"
        value={paste}
        onChange={(event) => changePaste(event.target.value)}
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
      <textarea id="result-box" readOnly value={resultText} />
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
