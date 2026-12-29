import { invoke } from "@tauri-apps/api/core";
import type { Engine, EngineAnonymiseResult, EngineStartResult } from "./engine";

const ENGINE_UNAVAILABLE_MESSAGE =
  "Python 3.12 is missing, or the engine could not start.";
const ANONYMISE_FAILED_MESSAGE = "The engine could not anonymise this paste.";
const INCOMPLETE_REPLY_MESSAGE =
  "The engine reply was not a complete anonymise result.";

type EngineAnonymiseMessage = {
  type?: string;
  token_count?: number;
  token_limit?: number;
  message?: string;
};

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

// Reads a short failure sentence from an engine reply or a thrown error.
function failureMessage(error: unknown, fallback: string): string {
  if (typeof error === "string" && error.trim().length > 0) {
    return error;
  }
  if (error instanceof Error && error.message.trim().length > 0) {
    return error.message;
  }
  return fallback;
}

// Turns the engine JSON result into the window anonymise result.
function anonymiseResultFromMessage(
  message: EngineAnonymiseMessage,
): EngineAnonymiseResult {
  if (
    message.type === "too_long" &&
    typeof message.token_count === "number" &&
    typeof message.token_limit === "number"
  ) {
    return {
      status: "too_long",
      tokenCount: message.token_count,
      tokenLimit: message.token_limit,
    };
  }
  if (message.type === "within_limit") {
    return { status: "within_limit" };
  }
  return {
    status: "failed",
    message: failureMessage(message.message, INCOMPLETE_REPLY_MESSAGE),
  };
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
    anonymise: async (paste: string) => {
      if (!isTauriWindow()) {
        return { status: "within_limit" };
      }
      try {
        const message = await invoke<EngineAnonymiseMessage>("anonymise", {
          text: paste,
        });
        return anonymiseResultFromMessage(message);
      } catch (error) {
        return {
          status: "failed",
          message: failureMessage(error, ANONYMISE_FAILED_MESSAGE),
        };
      }
    },
  };
}
