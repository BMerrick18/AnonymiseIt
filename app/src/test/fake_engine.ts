import type { Engine } from "../engine";

// A stand-in engine for screen tests. It never starts a Python process.
export function createFakeEngine(): Engine {
  return {
    start: async () => undefined,
  };
}
