import { invoke } from "@tauri-apps/api/core";
import { createTauriEngine } from "./tauri_engine";

vi.mock("@tauri-apps/api/core", () => ({
  invoke: vi.fn(),
}));

const invokeMock = vi.mocked(invoke);

// Marks the page as a Tauri window so the engine talks to invoke.
function markTauriWindow() {
  Object.defineProperty(window, "__TAURI_INTERNALS__", {
    value: {},
    configurable: true,
  });
}

// Removes the Tauri window mark after each test.
function unmarkTauriWindow() {
  Reflect.deleteProperty(window, "__TAURI_INTERNALS__");
}

beforeEach(() => {
  markTauriWindow();
  invokeMock.mockReset();
});

afterEach(() => {
  unmarkTauriWindow();
});

// Checks that a complete too-long reply becomes a too-long window result.
test("a complete too-long reply becomes a too-long result", async () => {
  invokeMock.mockResolvedValue({
    type: "too_long",
    token_count: 2500,
    token_limit: 2048,
  });

  const result = await createTauriEngine().anonymise("Patient lives in Leeds.");

  expect(result).toEqual({
    status: "too_long",
    tokenCount: 2500,
    tokenLimit: 2048,
  });
});

// Checks that a complete anonymised reply becomes an anonymised window result.
test("a complete anonymised reply becomes an anonymised result", async () => {
  invokeMock.mockResolvedValue({
    type: "anonymised",
    text: "Write to [EMAIL] today.",
    replacements: [{ original: "ben@example.com", placeholder: "[EMAIL]" }],
  });

  const result = await createTauriEngine().anonymise(
    "Write to ben@example.com today.",
  );

  expect(result).toEqual({
    status: "anonymised",
    text: "Write to [EMAIL] today.",
    replacements: [{ original: "ben@example.com", placeholder: "[EMAIL]" }],
  });
});

// Checks that an error reply becomes a failed window result.
test("an error reply becomes a failed result", async () => {
  invokeMock.mockResolvedValue({
    type: "error",
    message: "The engine request was not JSON.",
  });

  const result = await createTauriEngine().anonymise("Patient lives in Leeds.");

  expect(result).toEqual({
    status: "failed",
    message: "The engine request was not JSON.",
  });
});

// Checks that a too-long reply missing its numbers becomes a failed window result.
test("an incomplete too-long reply becomes a failed result", async () => {
  invokeMock.mockResolvedValue({ type: "too_long", token_count: 2500 });

  const result = await createTauriEngine().anonymise("Patient lives in Leeds.");

  expect(result).toEqual({
    status: "failed",
    message: "The engine reply was not a complete anonymise result.",
  });
});

// Checks that an anonymised reply missing its text becomes a failed window result.
test("an incomplete anonymised reply becomes a failed result", async () => {
  invokeMock.mockResolvedValue({
    type: "anonymised",
    replacements: [],
  });

  const result = await createTauriEngine().anonymise("Patient lives in Leeds.");

  expect(result).toEqual({
    status: "failed",
    message: "The engine reply was not a complete anonymise result.",
  });
});

// Checks that a ready start with a missing model still opens Anonymise.
test("a ready start reports a missing identifier model", async () => {
  invokeMock.mockResolvedValue({ tokenizer: "present", model: "missing" });

  const result = await createTauriEngine().start();

  expect(result).toEqual({ status: "ready", model: "missing" });
});

// Checks that a missing tokenizer start result stays a missing-tokenizer window result.
test("a missing tokenizer start result stays tokenizer missing", async () => {
  invokeMock.mockResolvedValue({ tokenizer: "missing", model: "missing" });

  const result = await createTauriEngine().start();

  expect(result).toEqual({ status: "tokenizer_missing" });
});

// Checks that a Tauri invoke failure becomes a failed result and does not throw.
test("an invoke failure becomes a failed result", async () => {
  invokeMock.mockRejectedValue("engine stdin was not available");

  const result = await createTauriEngine().anonymise("Patient lives in Leeds.");

  expect(result).toEqual({
    status: "failed",
    message: "engine stdin was not available",
  });
});
