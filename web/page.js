// Draws what the game prints and sends back what the player types.
const $ = (id) => document.getElementById(id);
const screen = $("screen"), input = $("answer");

const shared = new SharedArrayBuffer(4 * 1024 * 1024);
const signal = new Int32Array(shared, 0, 2);
const bytes = new Uint8Array(shared, 8);

let files = JSON.parse(localStorage.getItem("last-shift-basic") || "{}");
let edited = {};       // Files changed by the player since their last answer.
let waiting = false;   // True while the game is waiting for an answer.
let unfinished = "";   // Text printed without a line break yet.

function remember(newFiles) {
  files = newFiles;
  localStorage.setItem("last-shift-basic", JSON.stringify(files));
}

function addRow(text, color = "") {
  const choice = text.match(/^  (\d+)\. (.*)/);
  const row = document.createElement(choice ? "button" : "div");
  row.textContent = choice ? `${choice[1]}. ${choice[2]}` : text;
  row.className = choice ? "choice" : `row c${color}`;
  if (text.startsWith("== ")) row.classList.add("title");
  if (/^\s*\[[A-Z]/.test(text) || /^\s+\|/.test(text)) row.classList.add("map");
  if (choice) row.onclick = () => send(choice[1]);
  screen.append(row);
  return row;
}

let color = "";  // The terminal colour that is switched on right now.

function show(text) {
  const rows = (unfinished + text).split("\n");
  unfinished = rows.pop();
  for (const row of rows) {
    const codes = [...row.matchAll(/\x1b\[(\d+)m/g)].map((match) => match[1]);
    const plain = row.replace(/\x1b\[\d+m/g, "");
    addRow(plain, color || codes[0]);
    if (codes.length) color = codes.at(-1) === "0" ? "" : codes.at(-1);
  }
}

// Keep the newest text in view, starting from the player's last answer.
function scroll() {
  const last = [...screen.querySelectorAll(".typed")].at(-1);
  if (last) screen.scrollTop = last.offsetTop;
}

function send(text) {
  if (!waiting) return;
  waiting = false;
  // Replace the old menu with just the option that was picked.
  const choices = [...screen.querySelectorAll(".choice")];
  const picked = choices.find((choice) => choice.textContent.startsWith(`${text}. `));
  choices.forEach((choice) => choice.remove());
  screen.lastChild?.remove(); // The "Enter a number" prompt.
  addRow(`> ${picked ? picked.textContent : text}`).classList.add("typed");
  input.value = "";
  const data = new TextEncoder().encode(JSON.stringify({ text, edited }));
  edited = {};
  bytes.set(data);
  signal[1] = data.length;
  Atomics.store(signal, 0, 1);
  Atomics.notify(signal, 0);
}

function finish(message) {
  addRow(message);
  const again = document.createElement("button");
  again.textContent = "Start again";
  again.onclick = () => location.reload();
  screen.append(again);
  input.disabled = $("send").disabled = true;
  scroll();
}

const worker = new Worker("/web/worker.js");
worker.onerror = () => finish("The game could not start. Check your connection and try again.");
worker.onmessage = ({ data }) => {
  $("loading")?.remove();
  if (data.type === "show") show(data.text);
  if (data.type === "ask") {
    remember(data.files);
    show(`${data.prompt}\n`);
    scroll();
    waiting = true;
    input.disabled = $("send").disabled = false;
    if (matchMedia("(pointer: fine)").matches && !$("files").open) input.focus();
  }
  if (data.type === "end") { remember(data.files); finish(""); }
  if (data.type === "error") finish(data.text);
};

// How many letters fit on one line, so the game wraps its text to this screen.
const letter = document.createElement("canvas").getContext("2d");
letter.font = getComputedStyle(document.body).font;
const width = Math.min(76, Math.floor((screen.clientWidth - 48) / letter.measureText("0").width));
worker.postMessage({ shared, files, width });

$("form").onsubmit = (event) => { event.preventDefault(); send(input.value); };
for (const button of document.querySelectorAll("[data-key]")) {
  button.onclick = () => send(button.dataset.key);
}

// ---- the Files window
const showFile = () => { $("file-text").value = files[$("file-name").value] || ""; };
$("open-files").onclick = () => { showFile(); $("files").showModal(); };
$("file-name").onchange = showFile;
$("close-files").onclick = () => $("files").close();
$("save-file").onclick = () => {
  const name = $("file-name").value;
  files[name] = edited[name] = $("file-text").value;
  remember(files);
  $("files").close();
};
