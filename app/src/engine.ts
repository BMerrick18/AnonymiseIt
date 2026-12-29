// The result of starting the local engine.
export type EngineStartResult =
  | { status: "ready" }
  | { status: "tokenizer_missing" }
  | { status: "engine_unavailable"; message: string };

// The window talks to an engine through this small interface.
export type Engine = {
  start: () => Promise<EngineStartResult>;
};
