import type {
  Engine,
  EngineAnonymiseResult,
  EngineStartResult,
} from "../engine";

type FakeEngineOptions = {
  startResult?: EngineStartResult;
  anonymiseResult?: EngineAnonymiseResult;
  anonymiseResults?: EngineAnonymiseResult[];
  anonymiseError?: Error;
};

// Builds the queued anonymise results for one fake engine.
function fakeAnonymiseResults(
  options: FakeEngineOptions,
): EngineAnonymiseResult[] {
  if (options.anonymiseResults) {
    return [...options.anonymiseResults];
  }
  if (options.anonymiseResult) {
    return [options.anonymiseResult];
  }
  if (options.anonymiseError) {
    return [];
  }
  return [{ status: "within_limit" }];
}

// A stand-in engine for screen tests. It never starts a Python process.
export function createFakeEngine(options: FakeEngineOptions = {}): Engine {
  const startResult = options.startResult ?? { status: "ready" };
  const anonymiseResults = fakeAnonymiseResults(options);
  return {
    start: async () => startResult,
    anonymise: async () => {
      const nextResult = anonymiseResults.shift();
      if (nextResult) {
        return nextResult;
      }
      if (options.anonymiseError) {
        throw options.anonymiseError;
      }
      return { status: "within_limit" };
    },
  };
}
