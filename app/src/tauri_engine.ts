import { invoke } from "@tauri-apps/api/core";
import type { Engine } from "./engine";

// True when the screens are running inside the Tauri window.
function isTauriWindow(): boolean {
  return "__TAURI_INTERNALS__" in window;
}

// Starts the Python engine through the Tauri shell.
export function createTauriEngine(): Engine {
  return {
    start: async () => {
      if (!isTauriWindow()) {
        return;
      }
      await invoke("start_engine");
    },
  };
}
