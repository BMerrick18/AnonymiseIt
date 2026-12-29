// One automatic replacement from the original paste.
export type Replacement = {
  original: string;
  placeholder: string;
};

// Whether the identifier model file is present.
export type ModelState = "present" | "missing";

// The result of starting the local engine.
export type EngineStartResult =
  | { status: "ready"; model: ModelState }
  | { status: "tokenizer_missing" }
  | { status: "engine_unavailable"; message: string };

// The result of asking the engine to anonymise one paste.
export type EngineAnonymiseResult =
  | { status: "too_long"; tokenCount: number; tokenLimit: number }
  | { status: "anonymised"; text: string; replacements: Replacement[] }
  | { status: "failed"; message: string };

// The window talks to an engine through this small interface.
export type Engine = {
  start: () => Promise<EngineStartResult>;
  anonymise: (paste: string) => Promise<EngineAnonymiseResult>;
};
