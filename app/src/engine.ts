// The result of starting the local engine.
export type EngineStartResult =
  | { status: "ready" }
  | { status: "tokenizer_missing" }
  | { status: "engine_unavailable"; message: string };

// The result of asking the engine to anonymise one paste.
export type EngineAnonymiseResult =
  | { status: "too_long"; tokenCount: number; tokenLimit: number }
  | { status: "within_limit" }
  | { status: "failed"; message: string };

// The window talks to an engine through this small interface.
export type Engine = {
  start: () => Promise<EngineStartResult>;
  anonymise: (paste: string) => Promise<EngineAnonymiseResult>;
};
