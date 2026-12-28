// The window talks to an engine through this small interface.
export type Engine = {
  start: () => Promise<void>;
};
