import { invoke } from "@tauri-apps/api/core";
import type { Engine, EngineStartResult } from "./engine";

const ENGINE_UNAVAILABLE_MESSAGE =
  "Python 3.12 is missing, or the engine could not start.";

// True when the screens are running inside the Tauri window.
function isTauriWindow(): boolean {
  return "__TAURI_INTERNALS__" in window;
}

// Turns a Tauri start failure into a window start result.
function engineUnavailableResult(error: unknown): EngineStartResult {
  if (typeof error === "string" && error.trim().length > 0) {
    return { status: "engine_unavailable", message: error };
  }
  return { status: "engine_unavailable", message: ENGINE_UNAVAILABLE_MESSAGE };
}

// Starts the Python engine through the Tauri shell.
export function createTauriEngine(): Engine {
  return {
    start: async () => {
      if (!isTauriWindow()) {
        return { status: "ready" };
      }
      try {
        const tokenizer = await invoke<string>("start_engine");
        if (tokenizer === "missing") {
          return { status: "tokenizer_missing" };
        }
        return { status: "ready" };
      } catch (error) {
        return engineUnavailableResult(error);
      }
    },
  };
}
