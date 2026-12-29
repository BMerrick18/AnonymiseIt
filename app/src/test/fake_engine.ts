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
  anonymiseDelayMs?: number;
};

const DEFAULT_ANONYMISED_RESULT: EngineAnonymiseResult = {
  status: "anonymised",
  text: "",
  replacements: [],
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
  return [DEFAULT_ANONYMISED_RESULT];
}

// Waits for a fake engine delay so a test can see the working state.
function waitForDelay(delayMs: number): Promise<void> {
  return new Promise((resolve) => {
    setTimeout(resolve, delayMs);
  });
}

// A stand-in engine for screen tests. It never starts a Python process.
export function createFakeEngine(options: FakeEngineOptions = {}): Engine {
  const startResult = options.startResult ?? {
    status: "ready",
    model: "missing",
  };
  const anonymiseResults = fakeAnonymiseResults(options);
  return {
    start: async () => startResult,
    anonymise: async () => {
      if (options.anonymiseDelayMs) {
        await waitForDelay(options.anonymiseDelayMs);
      }
      const nextResult = anonymiseResults.shift();
      if (nextResult) {
        return nextResult;
      }
      if (options.anonymiseError) {
        throw options.anonymiseError;
      }
      return DEFAULT_ANONYMISED_RESULT;
    },
  };
}
