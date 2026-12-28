import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { App } from "./App";
import { createFakeEngine } from "./test/fake_engine";

// Draws the window with a fake engine so tests never start Python.
function renderWindow() {
  render(<App engine={createFakeEngine()} />);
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

  expect(screen.getByRole("button", { name: "Anonymise" })).toBeEnabled();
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
