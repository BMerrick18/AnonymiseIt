import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { App } from "./App";
import type { Engine } from "./engine";
import { createFakeEngine } from "./test/fake_engine";

// Draws the window with a fake engine so tests never start Python.
function renderWindow() {
  render(<App engine={createFakeEngine()} />);
}

// Wraps an engine and counts anonymise calls that have finished.
function createCountingEngine(engine: Engine): {
  engine: Engine;
  finishedAnonymiseCalls: () => number;
} {
  let finishedAnonymiseCalls = 0;
  return {
    engine: {
      start: () => engine.start(),
      anonymise: async (paste: string) => {
        try {
          return await engine.anonymise(paste);
        } finally {
          finishedAnonymiseCalls += 1;
        }
      },
    },
    finishedAnonymiseCalls: () => finishedAnonymiseCalls,
  };
}

// Checks that Anonymise stays disabled when the paste box is empty.
test("Anonymise stays disabled when the paste box is empty", () => {
  renderWindow();

  expect(screen.getByRole("button", { name: "Anonymise" })).toBeDisabled();
});

// Checks that Anonymise stays disabled when the paste box has only whitespace.
test("Anonymise stays disabled when the paste box has only whitespace", async () => {
  const user = userEvent.setup();
  renderWindow();

  await user.type(screen.getByLabelText("Paste"), "   ");

  expect(screen.getByRole("button", { name: "Anonymise" })).toBeDisabled();
});

// Checks that Anonymise becomes available when the paste box contains text.
test("Anonymise becomes available when the paste box contains text", async () => {
  const user = userEvent.setup();
  renderWindow();

  await user.type(screen.getByLabelText("Paste"), "Patient lives in Leeds.");

  await waitFor(() => {
    expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
  });
});

// Checks that the paste box accepts typed text.
test("the paste box accepts typed text", async () => {
  const user = userEvent.setup();
  renderWindow();

  await user.type(screen.getByLabelText("Paste"), "Hello");

  expect(screen.getByLabelText("Paste")).toHaveValue("Hello");
});

// Checks that the window shows the first-version controls.
test("the window shows the first-version controls", () => {
  renderWindow();

  expect(screen.getByLabelText("Paste")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Anonymise" })).toBeInTheDocument();
  expect(screen.getByLabelText("Result")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Switch style" })).toBeInTheDocument();
  expect(
    screen.getByRole("checkbox", { name: "I have checked the redaction" }),
  ).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Copy" })).toBeInTheDocument();
});

// Checks that a missing engine shows an error and Anonymise stays unavailable.
test("a missing engine shows an error and Anonymise stays unavailable", async () => {
  const user = userEvent.setup();
  render(
    <App
      engine={createFakeEngine({
        startResult: {
          status: "engine_unavailable",
          message:
            "Python 3.12 is missing, or the engine could not start. could not start the Python engine: program not found",
        },
      })}
    />,
  );

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Python 3.12 is missing, or the engine could not start.",
  );
  expect(screen.getByRole("alert")).toHaveTextContent(
    "could not start the Python engine: program not found",
  );

  await user.type(screen.getByLabelText("Paste"), "Patient lives in Leeds.");

  expect(screen.getByRole("button", { name: "Anonymise" })).toBeDisabled();
});

// Checks that a missing tokenizer still opens the window and keeps Anonymise disabled.
test("a missing tokenizer still opens the window, keeps Anonymise disabled, and says the tokenizer is missing", async () => {
  const user = userEvent.setup();
  render(
    <App
      engine={createFakeEngine({
        startResult: { status: "tokenizer_missing" },
      })}
    />,
  );

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "The tokenizer is missing.",
  );
  expect(screen.getByLabelText("Paste")).toBeInTheDocument();

  await user.type(screen.getByLabelText("Paste"), "Patient lives in Leeds.");

  expect(screen.getByRole("button", { name: "Anonymise" })).toBeDisabled();
});

// Checks that the window shows the paste limit in tokens and approximate characters.
test("the window shows the paste limit as 2048 tokens, approximately 7,000 characters", () => {
  renderWindow();

  expect(
    screen.getByText("2048 tokens, approximately 7,000 characters"),
  ).toBeInTheDocument();
});

// Checks that typing a long paste shows no token-limit warning.
test("typing a paste shows no token-limit warning", async () => {
  const user = userEvent.setup();
  renderWindow();

  await user.type(
    screen.getByLabelText("Paste"),
    "This paste is long enough to show that typing does not warn.",
  );

  expect(
    screen.queryByText(/This paste is \d+ tokens/),
  ).not.toBeInTheDocument();
});

// Checks that pasting text shows no token-limit warning.
test("pasting text shows no token-limit warning", async () => {
  const user = userEvent.setup();
  renderWindow();

  await user.click(screen.getByLabelText("Paste"));
  await user.paste("word ".repeat(3000));

  expect(screen.getByLabelText("Paste")).toHaveValue("word ".repeat(3000));
  expect(
    screen.queryByText(/This paste is \d+ tokens/),
  ).not.toBeInTheDocument();
});

// Checks that Anonymise on a paste over the limit shows the token count and the limit.
test("Anonymise on a paste over the limit shows the token count and the limit", async () => {
  const user = userEvent.setup();
  render(
    <App
      engine={createFakeEngine({
        anonymiseResult: {
          status: "too_long",
          tokenCount: 2500,
          tokenLimit: 2048,
        },
      })}
    />,
  );

  await user.type(screen.getByLabelText("Paste"), "Patient lives in Leeds.");
  await waitFor(() => {
    expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
  });
  await user.click(screen.getByRole("button", { name: "Anonymise" }));

  expect(
    await screen.findByText(
      "This paste is 2500 tokens. The limit is 2048 tokens.",
    ),
  ).toBeInTheDocument();
  expect(screen.getByLabelText("Result")).toHaveValue("");
});

// Checks that a paste within the limit is not rejected by the token cap.
test("Anonymise on a paste within the limit shows no too-long alert", async () => {
  const user = userEvent.setup();
  const countingEngine = createCountingEngine(createFakeEngine());
  render(<App engine={countingEngine.engine} />);

  await user.type(screen.getByLabelText("Paste"), "Patient lives in Leeds.");
  await waitFor(() => {
    expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
  });
  await user.click(screen.getByRole("button", { name: "Anonymise" }));
  await waitFor(() => {
    expect(countingEngine.finishedAnonymiseCalls()).toBe(1);
  });

  expect(
    screen.queryByText(/This paste is \d+ tokens/),
  ).not.toBeInTheDocument();
  expect(screen.getByLabelText("Result")).toHaveValue("");
});

// Checks that a failed Anonymise click is not treated as a short paste.
test("a failed Anonymise click is not treated as a short paste", async () => {
  const user = userEvent.setup();
  const countingEngine = createCountingEngine(
    createFakeEngine({
      anonymiseResults: [
        {
          status: "too_long",
          tokenCount: 2500,
          tokenLimit: 2048,
        },
        {
          status: "failed",
          message: "The engine request was not JSON.",
        },
      ],
    }),
  );
  render(<App engine={countingEngine.engine} />);

  await user.type(screen.getByLabelText("Paste"), "Patient lives in Leeds.");
  await waitFor(() => {
    expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
  });
  await user.click(screen.getByRole("button", { name: "Anonymise" }));

  expect(
    await screen.findByText(
      "This paste is 2500 tokens. The limit is 2048 tokens.",
    ),
  ).toBeInTheDocument();

  await user.click(screen.getByRole("button", { name: "Anonymise" }));
  await waitFor(() => {
    expect(countingEngine.finishedAnonymiseCalls()).toBe(2);
  });

  expect(screen.getByLabelText("Paste")).toHaveValue("Patient lives in Leeds.");
  expect(screen.getByLabelText("Result")).toHaveValue("");
  expect(
    screen.getByText("This paste is 2500 tokens. The limit is 2048 tokens."),
  ).toBeInTheDocument();
  expect(screen.getByText("The engine request was not JSON.")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Copy" })).toBeDisabled();
  expect(
    screen.getByText("2048 tokens, approximately 7,000 characters"),
  ).toBeInTheDocument();
});

// Checks that a missing identifier model still allows Anonymise and says the model is missing.
test("a missing identifier model still allows Anonymise and says the model is missing", async () => {
  const user = userEvent.setup();
  render(
    <App
      engine={createFakeEngine({
        startResult: { status: "ready", model: "missing" },
        anonymiseResult: {
          status: "anonymised",
          text: "Write to [EMAIL] today.",
          replacements: [
            { original: "ben@example.com", placeholder: "[EMAIL]" },
          ],
        },
      })}
    />,
  );

  expect(await screen.findByRole("alert")).toHaveTextContent(
    "The identifier model is missing.",
  );

  await user.type(
    screen.getByLabelText("Paste"),
    "Write to ben@example.com today.",
  );
  await waitFor(() => {
    expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
  });
  await user.click(screen.getByRole("button", { name: "Anonymise" }));

  await waitFor(() => {
    expect(screen.getByLabelText("Result")).toHaveValue(
      "Write to [EMAIL] today.",
    );
  });
});

// Checks that a running anonymise shows that the window is working and keeps Anonymise disabled.
test("a running anonymise shows that the window is working", async () => {
  const user = userEvent.setup();
  render(
    <App
      engine={createFakeEngine({
        anonymiseDelayMs: 200,
        anonymiseResult: {
          status: "anonymised",
          text: "Write to [EMAIL] today.",
          replacements: [
            { original: "ben@example.com", placeholder: "[EMAIL]" },
          ],
        },
      })}
    />,
  );

  await user.type(
    screen.getByLabelText("Paste"),
    "Write to ben@example.com today.",
  );
  await waitFor(() => {
    expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
  });
  await user.click(screen.getByRole("button", { name: "Anonymise" }));

  expect(await screen.findByText("Anonymise is working.")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Anonymise" })).toBeDisabled();

  await waitFor(() => {
    expect(screen.getByLabelText("Result")).toHaveValue(
      "Write to [EMAIL] today.",
    );
  });
  expect(screen.queryByText("Anonymise is working.")).not.toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
});

// Checks that a present identifier model does not show the missing-model message.
test("a present identifier model does not say the model is missing", async () => {
  render(
    <App
      engine={createFakeEngine({
        startResult: { status: "ready", model: "present" },
      })}
    />,
  );

  await waitFor(() => {
    expect(screen.getByLabelText("Paste")).toBeInTheDocument();
  });
  expect(
    screen.queryByText("The identifier model is missing."),
  ).not.toBeInTheDocument();
});

// Checks that editing the paste clears the result and the stored replacements.
test("editing the paste clears the result", async () => {
  const user = userEvent.setup();
  render(
    <App
      engine={createFakeEngine({
        anonymiseResult: {
          status: "anonymised",
          text: "Write to [EMAIL] today.",
          replacements: [
            { original: "ben@example.com", placeholder: "[EMAIL]" },
          ],
        },
      })}
    />,
  );

  await user.type(
    screen.getByLabelText("Paste"),
    "Write to ben@example.com today.",
  );
  await waitFor(() => {
    expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
  });
  await user.click(screen.getByRole("button", { name: "Anonymise" }));
  await waitFor(() => {
    expect(screen.getByLabelText("Result")).toHaveValue(
      "Write to [EMAIL] today.",
    );
  });

  await user.type(screen.getByLabelText("Paste"), " more");

  expect(screen.getByLabelText("Result")).toHaveValue("");
});

// Checks that Anonymise shows the cleaned text with the email placeholder.
test("Anonymise replaces an email with [EMAIL] in the result box", async () => {
  const user = userEvent.setup();
  render(
    <App
      engine={createFakeEngine({
        anonymiseResult: {
          status: "anonymised",
          text: "Write to [EMAIL] today.",
          replacements: [
            { original: "ben@example.com", placeholder: "[EMAIL]" },
          ],
        },
      })}
    />,
  );

  await user.type(
    screen.getByLabelText("Paste"),
    "Write to ben@example.com today.",
  );
  await waitFor(() => {
    expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
  });
  await user.click(screen.getByRole("button", { name: "Anonymise" }));

  await waitFor(() => {
    expect(screen.getByLabelText("Result")).toHaveValue(
      "Write to [EMAIL] today.",
    );
  });
});

// Checks that an engine failure shows an error, leaves the paste, and keeps Copy disabled.
test("an engine failure shows an error, leaves the paste, and keeps Copy disabled", async () => {
  const user = userEvent.setup();
  render(
    <App
      engine={createFakeEngine({
        anonymiseResult: {
          status: "failed",
          message: "The engine could not anonymise this paste.",
        },
      })}
    />,
  );

  await user.type(
    screen.getByLabelText("Paste"),
    "Write to ben@example.com today.",
  );
  await waitFor(() => {
    expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
  });
  await user.click(screen.getByRole("button", { name: "Anonymise" }));

  expect(
    await screen.findByText("The engine could not anonymise this paste."),
  ).toBeInTheDocument();
  expect(screen.getByLabelText("Paste")).toHaveValue(
    "Write to ben@example.com today.",
  );
  expect(screen.getByLabelText("Result")).toHaveValue("");
  expect(screen.getByRole("button", { name: "Copy" })).toBeDisabled();
});

// Checks that a thrown engine error is not treated as a short paste.
test("a thrown Anonymise error is not treated as a short paste", async () => {
  const user = userEvent.setup();
  const countingEngine = createCountingEngine(
    createFakeEngine({
      anonymiseResults: [
        {
          status: "too_long",
          tokenCount: 2500,
          tokenLimit: 2048,
        },
      ],
      anonymiseError: new Error("The engine request was not JSON."),
    }),
  );
  render(<App engine={countingEngine.engine} />);

  await user.type(screen.getByLabelText("Paste"), "Patient lives in Leeds.");
  await waitFor(() => {
    expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
  });
  await user.click(screen.getByRole("button", { name: "Anonymise" }));

  expect(
    await screen.findByText(
      "This paste is 2500 tokens. The limit is 2048 tokens.",
    ),
  ).toBeInTheDocument();

  await user.click(screen.getByRole("button", { name: "Anonymise" }));
  await waitFor(() => {
    expect(countingEngine.finishedAnonymiseCalls()).toBe(2);
  });

  expect(screen.getByLabelText("Paste")).toHaveValue("Patient lives in Leeds.");
  expect(screen.getByLabelText("Result")).toHaveValue("");
  expect(
    screen.getByText("This paste is 2500 tokens. The limit is 2048 tokens."),
  ).toBeInTheDocument();
  expect(screen.getByText("The engine could not anonymise this paste.")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Copy" })).toBeDisabled();
});
