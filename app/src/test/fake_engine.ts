import type { Engine, EngineStartResult } from "../engine";

type FakeEngineOptions = {
  startResult?: EngineStartResult;
};

// A stand-in engine for screen tests. It never starts a Python process.
export function createFakeEngine(options: FakeEngineOptions = {}): Engine {
  const startResult = options.startResult ?? { status: "ready" };
  return {
    start: async () => startResult,
  };
}
