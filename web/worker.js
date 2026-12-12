// Runs the real Python game in the background, so it can wait for input
// without freezing the page.
importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");

const CODE = [
  "main.py",
  "engine/__init__.py", "engine/game_engine.py", "engine/state.py", "engine/ui.py",
  "content/__init__.py", "content/npcs.py", "content/story.py",
  "systems/__init__.py", "systems/challenges.py", "systems/inventory.py",
  "security/__init__.py", "security/security.py", "security/save_load.py",
];
const PLAYER_FILES = ["audit_log.txt", "savegame.json", ".game_key"];

// Replaces print() and input() with versions that talk to the page.
const START = `
import builtins, sys
from js import show, ask, columns

class Screen:
    def write(self, text):
        show(text)
    def flush(self):
        pass
    def isatty(self):
        return True

sys.stdout = Screen()
builtins.input = lambda prompt="": ask(prompt)
sys.path.insert(0, "/game")
import engine.ui
engine.ui.WIDTH = columns
import main
main.main()
`;

onmessage = async ({ data: { shared, files, width } }) => {
  try {
    const python = await loadPyodide();
    const signal = new Int32Array(shared, 0, 2);
    const bytes = new Uint8Array(shared, 8);

    const write = (name, text) => python.FS.writeFile(`/game/${name}`, text);
    const readFiles = () => Object.fromEntries(
      PLAYER_FILES.filter((name) => python.FS.analyzePath(`/game/${name}`).exists)
        .map((name) => [name, python.FS.readFile(`/game/${name}`, { encoding: "utf8" })]));

    self.columns = width;
    self.show = (text) => postMessage({ type: "show", text });
    self.ask = (prompt) => {
      Atomics.store(signal, 0, 0);
      postMessage({ type: "ask", prompt, files: readFiles() });
      Atomics.wait(signal, 0, 0); // Sleep until the page sends an answer.
      const answer = JSON.parse(new TextDecoder().decode(bytes.slice(0, signal[1])));
      for (const [name, text] of Object.entries(answer.edited)) write(name, text);
      return answer.text;
    };

    for (const folder of ["", "/engine", "/content", "/systems", "/security"]) {
      python.FS.mkdir(`/game${folder}`);
    }
    await Promise.all(CODE.map(async (name) => {
      const response = await fetch(`/${name}`);
      if (!response.ok) throw new Error(`Could not load ${name}`);
      write(name, await response.text());
    }));
    for (const [name, text] of Object.entries(files)) write(name, text);

    python.runPython(START);
    postMessage({ type: "end", files: readFiles() });
  } catch (error) {
    postMessage({ type: "error", text: String(error) });
  }
};
