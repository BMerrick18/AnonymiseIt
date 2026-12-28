import { useEffect, useState } from "react";
import type { Engine } from "./engine";

type AppProps = {
  engine: Engine;
};

// True when the paste has at least one non-whitespace character.
function pasteHasText(paste: string): boolean {
  return paste.trim().length > 0;
}

// Draws the AnonymiseIt window.
export function App({ engine }: AppProps) {
  const [paste, setPaste] = useState("");

  useEffect(() => {
    void engine.start();
  }, [engine]);

  return (
    <main>
      <label htmlFor="paste-box">Paste</label>
      <textarea
        id="paste-box"
        value={paste}
        onChange={(event) => setPaste(event.target.value)}
      />
      <button type="button" disabled={!pasteHasText(paste)}>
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
