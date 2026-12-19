"""Sorting Lab - graphical interface (opens in the web browser).

Run with:  python gui.py        Stop with: Ctrl+C in the terminal

Only Python's standard library is used and nothing leaves this computer.
Arrays, test inputs and running the algorithms all come from main.py, so this
page and the text menu give the same results.

How it works: the browser shows PAGE (bottom of this file). Every time the user
changes something, the page sends the choice to one of the functions in
ACTIONS and draws the answer.
"""

from __future__ import annotations

import json
import re
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import main as lab

MAX_CELLS = 40   # longer arrays are shortened on screen only
MAX_STEPS = 200  # longer traces are shortened on screen only

ALGORITHMS: dict = {}  # filled by main()


# ------------------------------------------------------- preparing the answers

def short_array(values: list) -> dict:
    """The first cells of an array, plus its real length."""
    return {"cells": values[:MAX_CELLS], "length": len(values)}


def split_step(step: str) -> list:
    """Split 'merge [1] + [2] -> [1, 2]' into texts and arrays, in order."""
    parts = []
    for piece in re.split(r"(\[[^\]]*\])", step):
        if piece.startswith("["):
            parts.append(short_array([cell.strip() for cell in piece[1:-1].split(",")]))
        elif piece.strip():
            parts.append(piece.strip())
    return parts


def build_array(choice: dict) -> list[int]:
    """Build the array the user asked for. Raise ValueError if it is invalid."""
    kind = choice["kind"]
    if kind == "Example":
        return lab.TEST_INPUTS[choice["algorithm"]][choice["example"]][1]
    if kind == "Custom":
        return lab.parse_array(choice["custom"])
    seed = lab.DEFAULT_SEED
    if kind == "Random":
        try:
            seed = int(choice["seed"])
        except ValueError:
            raise ValueError("The seed must be a whole number.") from None
    return lab.generate_array(kind, choice["size"], seed)


def summary(result: dict) -> dict:
    """The fields of a result that every view needs."""
    return {
        "algorithm": result["algorithm"],
        "kind": result["kind"],
        "n": result["n"],
        "comparisons": result["comparisons"],
        "text": lab.format_comparisons(result),
        "status": result["status"],
    }


def get_options(choice: dict) -> dict:
    """What the page needs to draw its buttons."""
    return {
        "algorithms": [
            {"file": file, "name": module.ALGORITHM_NAME,
             "examples": [label for label, _ in lab.TEST_INPUTS[file]]}
            for file, module in ALGORITHMS.items()
        ],
        "kinds": lab.KINDS,
        "sizes": lab.SIZES,
        "seed": lab.DEFAULT_SEED,
        "missing": [f"{file}.py" for file in lab.ALGORITHM_FILES if file not in ALGORITHMS],
    }


def run_one(choice: dict) -> dict:
    """Run one algorithm with its trace."""
    data = build_array(choice)
    module = ALGORITHMS[choice["algorithm"]]
    result = lab.run_algorithm(module, data, choice["kind"], trace=True)
    return summary(result) | {
        "input": short_array(data),
        "output": short_array(result["sorted_array"]),
        "steps": [split_step(step) for step in result["trace"][:MAX_STEPS]],
        "step_count": len(result["trace"]),
        "notes": module.NOTES,
    }


def run_all(choice: dict) -> dict:
    """Run every algorithm on the same array."""
    data = build_array(choice)
    results = lab.run_all(ALGORITHMS, data, choice["kind"])
    return {"input": short_array(data), "results": [summary(r) for r in results]}


def run_table(choice: dict) -> dict:
    """Run every algorithm on every kind and size."""
    return {"results": [summary(r) for r in lab.run_experiments(ALGORITHMS)]}


ACTIONS = {"/options": get_options, "/one": run_one, "/all": run_all, "/table": run_table}


# ------------------------------------------------------------------ web server

class Handler(BaseHTTPRequestHandler):
    """GET / returns the page. POST /<action> runs one of the ACTIONS."""

    def do_GET(self) -> None:
        if self.path == "/":
            self.reply(200, "text/html", PAGE)
        else:
            self.reply(404, "text/plain", "Not found")

    def do_POST(self) -> None:
        action = ACTIONS.get(self.path)
        if action is None:
            self.reply(404, "text/plain", "Not found")
            return
        choice = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            answer = action(choice)
        except ValueError as error:  # invalid input: the page shows the message
            answer = {"error": str(error)}
        self.reply(200, "application/json", json.dumps(answer))

    def reply(self, status: int, content_type: str, text: str) -> None:
        body = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:
        """Keep the terminal quiet."""


def main() -> None:
    sys.setrecursionlimit(max(sys.getrecursionlimit(), lab.RECURSION_LIMIT))
    threading.stack_size(64 * 1024 * 1024)  # quick sort recurses deeply on sorted input
    ALGORITHMS.update(lab.load_algorithms())
    if not ALGORITHMS:
        print("No algorithm file could be loaded.")
        return
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)  # 0 = any free port
    address = f"http://127.0.0.1:{server.server_port}/"
    print(f"Sorting Lab is open at {address}\nPress Ctrl+C to stop.", flush=True)
    webbrowser.open(address)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nGoodbye!")


# -------------------------------------------------------------------- the page

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sorting Lab</title>
<link rel="icon" href="data:,">
<style>
:root {
  color-scheme: light dark;
  --page: #f4f6f8; --card: #ffffff; --ink: #17202b; --soft: #586473; --line: #dae0e7;
  --cell: #eef2f6; --accent: #1f66c1; --on-accent: #ffffff; --tint: #e3eefb;
  --bad: #b3261e; --bad-tint: #fcebea;
}
@media (prefers-color-scheme: dark) {
  :root {
    --page: #12161b; --card: #1b2129; --ink: #e9edf2; --soft: #a0acba; --line: #313a45;
    --cell: #28303a; --accent: #6ba6f2; --on-accent: #0d1722; --tint: #203450;
    --bad: #ff9d94; --bad-tint: #3d2321;
  }
}
* { box-sizing: border-box; }
[hidden] { display: none !important; }
body { margin: 0; background: var(--page); color: var(--ink);
       font: 16px/1.5 system-ui, "Segoe UI", "Fira Sans", "DejaVu Sans", sans-serif; }
main, .bar { max-width: 1080px; margin: 0 auto; padding: 0 24px; }
header { background: var(--card); border-bottom: 1px solid var(--line); }
.bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 36px; }
h1 { font-size: 20px; margin: 14px 0; }
h2 { font-size: 17px; margin: 0 0 14px; }
button, select, input { font: inherit; color: inherit; }
button { cursor: pointer; }
:focus-visible { outline: 3px solid var(--accent); outline-offset: 2px; }

.tabs { display: flex; gap: 24px; }
.tabs button { background: none; border: 0; border-bottom: 3px solid transparent;
               padding: 15px 0 12px; color: var(--soft); }
.tabs button[aria-pressed=true] { color: var(--ink); border-color: var(--accent); font-weight: 600; }

main { padding-top: 24px; padding-bottom: 48px; }
section { background: var(--card); border: 1px solid var(--line); border-radius: 10px;
          padding: 20px 22px; margin-bottom: 18px; }
.field { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 14px; }
.field + .field { margin-top: 14px; }
.field > .name { width: 84px; color: var(--soft); }
.choices { display: flex; flex-wrap: wrap; gap: 8px; }
.choices button, .plain { background: var(--card); border: 1px solid var(--line);
                          border-radius: 8px; padding: 7px 15px; }
.choices button:hover, .plain:hover { border-color: var(--accent); }
.choices button[aria-pressed=true] { background: var(--accent); border-color: var(--accent);
                                     color: var(--on-accent); font-weight: 600; }
select, input { background: var(--card); border: 1px solid var(--line); border-radius: 8px;
                padding: 7px 11px; max-width: 100%; }
#seed { width: 110px; } #custom { width: 440px; }

.error { background: var(--bad-tint); color: var(--bad); border-radius: 8px;
         padding: 11px 15px; margin: 0 0 18px; }
.result { display: grid; grid-template-columns: 1fr auto; gap: 12px 40px; align-items: center; }
.count { text-align: right; }
.count b { display: block; font-size: 40px; line-height: 1.1; }
.label, .hint { color: var(--soft); font-size: 14px; }
.hint { margin: 14px 0 0; }
.array { display: flex; flex-wrap: wrap; gap: 4px; align-items: flex-start; }
.label + .array { margin: 4px 0 12px; }
.cell { min-width: 36px; padding: 4px 7px; text-align: center; background: var(--cell);
        border-radius: 5px; font-variant-numeric: tabular-nums; }
.done .cell { background: var(--tint); }
.cell u { color: var(--accent); font-weight: 700; text-underline-offset: 3px; }
.index { display: block; text-align: center; font-size: 12px; color: var(--soft); }
.more { align-self: center; color: var(--soft); font-size: 14px; padding-left: 6px; }

ol { list-style: none; margin: 0; padding: 0; }
li { display: flex; gap: 14px; padding: 11px 0; border-top: 1px solid var(--line); }
li:first-child { border-top: 0; padding-top: 0; }
li > .number { flex: 0 0 34px; color: var(--soft); text-align: right; padding-top: 4px;
               font-variant-numeric: tabular-nums; }
.parts { display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: flex-start; min-width: 0; }
.parts > span { padding-top: 4px; }
pre { margin: 0; overflow-x: auto; font: 14px/1.6 ui-monospace, "DejaVu Sans Mono", Consolas, monospace; }

.bars { display: grid; grid-template-columns: max-content 1fr; gap: 14px 18px; align-items: center; }
.track { display: flex; align-items: center; gap: 10px; }
.fill { height: 22px; min-width: 2px; background: var(--accent); border-radius: 0 4px 4px 0; }
.track span { white-space: nowrap; font-variant-numeric: tabular-nums; }
.track .bad { color: var(--bad); white-space: normal; }

.scroll { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }
th, td { padding: 9px 12px; text-align: right; border-bottom: 1px solid var(--line); white-space: nowrap; }
th { font-weight: 600; } thead th { color: var(--soft); font-size: 14px; }
th:first-child { text-align: left; padding-left: 0; }
thead tr:first-child th { text-align: center; border-bottom: 0; color: var(--ink); font-size: 16px; }
.start { border-left: 1px solid var(--line); }
td.na { color: var(--soft); }
@media (max-width: 640px) { .result { grid-template-columns: 1fr; } .count { text-align: left; }
                            .field > .name { width: 100%; } }
</style>
</head>
<body>
<header><div class="bar">
  <h1>Sorting Lab</h1>
  <nav class="tabs" id="tabs"></nav>
</div></header>

<main>
  <section id="controls">
    <div class="field" id="algorithmField"><span class="name">Algorithm</span><div class="choices" id="algorithms"></div></div>
    <div class="field"><span class="name">Input</span><div class="choices" id="kinds"></div></div>
    <div class="field" id="exampleField"><label class="name" for="example">Example</label><select id="example"></select></div>
    <div class="field" id="sizeField"><span class="name">Size n</span><div class="choices" id="sizes"></div></div>
    <div class="field" id="seedField"><label class="name" for="seed">Seed</label><input id="seed" inputmode="numeric">
      <button class="plain" id="shuffle">Try another random array</button></div>
    <div class="field" id="customField"><label class="name" for="custom">Numbers</label>
      <input id="custom" value="5, 3, 8, 1, 9, 2"></div>
  </section>
  <p class="error" id="error" role="alert" hidden></p>
  <div id="view" aria-live="polite"></div>
</main>

<script>
const $ = id => document.getElementById(id);
const TABS = {one: "Run one algorithm", all: "Compare all", table: "Results table"};
const state = {tab: "one", algorithm: "", kind: "Example", example: 0, size: 10};
let options, latest = 0;

// Create an element: make("div", "class", child, child...). Text is always escaped.
function make(tag, className, ...children) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.append(...children);
  return element;
}

async function ask(action, choice) {
  const answer = await fetch("/" + action, {method: "POST", body: JSON.stringify(choice)});
  if (!answer.ok) throw new Error("status " + answer.status);
  return answer.json();
}

// ---------------------------------------------------------------- controls

function drawChoices(id, items, selected, pick) {
  if ($(id).childElementCount !== items.length) {
    $(id).replaceChildren(...items.map(([, label]) => make("button", "", label)));
  }
  items.forEach(([value, label], i) => {
    const button = $(id).children[i];
    button.setAttribute("aria-pressed", value === selected);
    button.onclick = () => { pick(value); update(); };
  });
}

function drawControls() {
  const one = state.tab === "one";
  if (!one && state.kind === "Example") state.kind = "Random";  // examples belong to one algorithm
  const kinds = [...options.kinds, "Custom"].map(kind => [kind, kind]);
  if (one) kinds.unshift(["Example", "Project example"]);

  drawChoices("tabs", Object.entries(TABS), state.tab, value => state.tab = value);
  drawChoices("algorithms", options.algorithms.map(a => [a.file, a.name]), state.algorithm,
              value => { state.algorithm = value; state.example = 0; });
  drawChoices("kinds", kinds, state.kind, value => state.kind = value);
  drawChoices("sizes", options.sizes.map(size => [size, String(size)]), state.size,
              value => state.size = value);
  const examples = options.algorithms.find(a => a.file === state.algorithm).examples;
  $("example").replaceChildren(...examples.map((label, i) => new Option(label, i)));
  $("example").value = state.example;

  $("controls").hidden = state.tab === "table";
  $("algorithmField").hidden = !one;
  $("exampleField").hidden = state.kind !== "Example";
  $("sizeField").hidden = !options.kinds.includes(state.kind);
  $("seedField").hidden = state.kind !== "Random";
  $("customField").hidden = state.kind !== "Custom";
}

// ------------------------------------------------------------------- views

// An array as a row of cells. indexes: write 0, 1, 2... below. digit: underline that digit.
function drawArray(array, {className = "", indexes = false, digit = -1} = {}) {
  const row = make("div", "array " + className);
  array.cells.forEach((value, i) => {
    const text = String(value), at = text.length - 1 - digit;
    const cell = make("div", "cell");
    if (digit >= 0 && at >= 0) cell.append(text.slice(0, at), make("u", "", text[at]), text.slice(at + 1));
    else cell.append(text);
    row.append(indexes ? make("div", "", cell, make("span", "index", String(i))) : cell);
  });
  const hidden = array.length - array.cells.length;
  if (hidden > 0) row.append(make("span", "more", `... and ${hidden} more`));
  return row;
}

function drawSteps(data) {
  const counting = state.algorithm === "counting_sort";
  const list = make("ol");
  data.steps.forEach((step, i) => {
    const pass = /^after the (10*)s digit/.exec(step[0]);
    const look = {indexes: counting, digit: pass ? pass[1].length - 1 : -1};
    const parts = step.map(part => typeof part === "string" ? make("span", "", part) : drawArray(part, look));
    list.append(make("li", "", make("span", "number", String(i + 1)), make("div", "parts", ...parts)));
  });
  const box = make("section", "", make("h2", "", `Steps (${data.step_count})`), list);
  if (!data.step_count) list.replaceWith(make("p", "hint", "Nothing to do: the array is too short to need a step."));
  if (data.step_count > data.steps.length)
    box.append(make("p", "hint", `Showing the first ${data.steps.length} of ${data.step_count} steps.`));
  return box;
}

function viewOne(data) {
  if (data.status !== "OK") return showError(data.algorithm + ": " + data.status);
  const number = data.comparisons === null ? "N/A" : data.comparisons.toLocaleString("en");
  const under = data.comparisons === null ? "never compares elements" : "comparisons";
  $("view").replaceChildren(
    make("section", "result",
      make("div", "",
        make("div", "label", `Input (n = ${data.n})`), drawArray(data.input),
        make("div", "label", "Sorted"), drawArray(data.output, {className: "done"})),
      make("div", "count", make("b", "", number), make("span", "label", under))),
    drawSteps(data),
    make("section", "", make("h2", "", "Why it behaves this way"), make("pre", "", data.notes)));
}

function viewAll(data) {
  const most = Math.max(1, ...data.results.map(r => r.comparisons || 0));
  const bars = make("div", "bars");
  for (const r of data.results) {
    const track = make("div", "track");
    if (r.status !== "OK") track.append(make("span", "bad", r.status));
    else if (r.comparisons === null) track.append(make("span", "label", "N/A, never compares elements"));
    else {
      const fill = make("div", "fill");
      fill.style.width = `calc((100% - 90px) * ${r.comparisons / most})`;
      track.append(fill, make("span", "", r.comparisons.toLocaleString("en")));
    }
    bars.append(make("div", "", r.algorithm), track);
  }
  $("view").replaceChildren(
    make("section", "", make("div", "label", `Input (n = ${data.input.length})`), drawArray(data.input)),
    make("section", "", make("h2", "", "Number of comparisons"), bars));
}

function viewTable(data) {
  const top = make("tr", "", make("th"));
  const sizes = make("tr", "", make("th", "", "Algorithm"));
  for (const kind of options.kinds) {
    const cell = make("th", "start", kind);
    cell.colSpan = options.sizes.length;
    top.append(cell);
    options.sizes.forEach((n, i) => sizes.append(make("th", i ? "" : "start", "n = " + n)));
  }
  const body = make("tbody");
  for (const {name} of options.algorithms) {
    const row = make("tr", "", make("th", "", name));
    for (const kind of options.kinds) options.sizes.forEach((n, i) => {
      const r = data.results.find(r => r.algorithm === name && r.kind === kind && r.n === n);
      const text = r.comparisons === null ? r.text : r.comparisons.toLocaleString("en");
      const cell = make("td", (i ? "" : "start") + (r.comparisons === null ? " na" : ""), text);
      if (r.status !== "OK") cell.title = r.status;
      row.append(cell);
    });
    body.append(row);
  }
  $("view").replaceChildren(make("section", "", make("h2", "", "Number of comparisons"),
    make("div", "scroll", make("table", "", make("thead", "", top, sizes), body)),
    make("p", "hint", `Random arrays use seed ${options.seed}. N/A: counting and radix sort never compare elements.`)));
}

function showError(text) {
  $("error").textContent = text;
  $("error").hidden = false;
  $("view").replaceChildren();
}

// Redraw the controls, run the current choice and show the answer.
async function update() {
  drawControls();
  const mine = ++latest;  // an older, slower answer must not replace a newer one
  const choice = {...state, seed: $("seed").value, custom: $("custom").value};
  let data;
  try { data = await ask(state.tab, choice); }
  catch { data = {error: "No answer from the program. Is python gui.py still running?"}; }
  if (mine !== latest) return;
  $("error").hidden = true;
  if (data.error) showError(data.error);
  else ({one: viewOne, all: viewAll, table: viewTable})[choice.tab](data);
}

$("example").onchange = () => { state.example = Number($("example").value); update(); };
$("shuffle").onclick = () => { $("seed").value = Math.floor(Math.random() * 10000); update(); };
$("seed").oninput = $("custom").oninput = update;

ask("options", {}).then(answer => {
  options = answer;
  state.algorithm = options.algorithms[0].file;
  $("seed").value = options.seed;
  if (options.missing.length)
    document.querySelector("main").prepend(make("p", "error", "Could not load " + options.missing.join(", ") + ". The terminal shows the reason."));
  update();
});
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
