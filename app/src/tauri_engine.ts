import { invoke } from "@tauri-apps/api/core";
import type {
  Engine,
  EngineAnonymiseResult,
  EngineStartResult,
  ModelState,
  Replacement,
} from "./engine";

const ENGINE_UNAVAILABLE_MESSAGE =
  "Python 3.12 is missing, or the engine could not start.";
const ANONYMISE_FAILED_MESSAGE = "The engine could not anonymise this paste.";
const INCOMPLETE_REPLY_MESSAGE =
  "The engine reply was not a complete anonymise result.";

type EngineStartMessage = {
  tokenizer?: string;
  model?: string;
};

type EngineAnonymiseMessage = {
  type?: string;
  token_count?: number;
  token_limit?: number;
  text?: string;
  replacements?: Replacement[];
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

// True when the value is a present-or-missing model state.
function isModelState(value: string | undefined): value is ModelState {
  return value === "present" || value === "missing";
}

// True when every replacement has an original and a placeholder.
function isReplacementList(value: Replacement[] | undefined): value is Replacement[] {
  if (!Array.isArray(value)) {
    return false;
  }
  return value.every(
    (item) =>
      typeof item?.original === "string" && typeof item?.placeholder === "string",
  );
}

// Turns the engine start JSON into the window start result.
function startResultFromMessage(message: EngineStartMessage): EngineStartResult {
  if (message.tokenizer === "missing") {
    return { status: "tokenizer_missing" };
  }
  if (message.tokenizer === "present" && isModelState(message.model)) {
    return { status: "ready", model: message.model };
  }
  return {
    status: "engine_unavailable",
    message: ENGINE_UNAVAILABLE_MESSAGE,
  };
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
  if (
    message.type === "anonymised" &&
    typeof message.text === "string" &&
    isReplacementList(message.replacements)
  ) {
    return {
      status: "anonymised",
      text: message.text,
      replacements: message.replacements,
    };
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
        return { status: "ready", model: "missing" };
      }
      try {
        const message = await invoke<EngineStartMessage>("start_engine");
        return startResultFromMessage(message);
      } catch (error) {
        return engineUnavailableResult(error);
      }
    },
    anonymise: async (paste: string) => {
      if (!isTauriWindow()) {
        return {
          status: "anonymised",
          text: paste,
          replacements: [],
        };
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
