"""Sorting Lab - graphical interface.

Run with:  python gui.py

This file only draws the window. Arrays, test inputs and running the algorithms
all come from main.py, so the window and the text menu give the same results.
"""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import messagebox, ttk

import main as lab

CUSTOM = "Custom"
CURRENT_ARRAY = "Current array"
MAX_LINE = 1500  # longer lines are shortened on screen: they freeze the text box


def shorten(line: str) -> str:
    """Cut a very long line for display only. The result itself is not changed."""
    if len(line) <= MAX_LINE:
        return line
    hidden = len(line) - MAX_LINE
    return f"{line[:MAX_LINE]} ... ({hidden} more characters not shown)"


class SortingLabApp:
    """The main window."""

    def __init__(self, root: tk.Tk, algorithms: dict) -> None:
        self.root = root
        self.algorithms = algorithms
        self.file_names = {m.ALGORITHM_NAME: name for name, m in algorithms.items()}

        self.data: list[int] = []
        self.data_kind = ""

        self.kind = tk.StringVar(value="Random")
        self.size = tk.IntVar(value=lab.SIZES[0])
        self.seed = tk.StringVar(value=str(lab.DEFAULT_SEED))
        self.custom = tk.StringVar(value="5, 3, 8, 1, 9, 2")
        self.algorithm = tk.StringVar(value=next(iter(self.file_names)))
        self.input_choice = tk.StringVar(value=CURRENT_ARRAY)
        self.array_text = tk.StringVar()
        self.message = tk.StringVar()

        root.title("Sorting Lab")
        root.geometry("1120x720")
        root.minsize(900, 620)
        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)

        self.build_controls()
        self.build_output()
        self.on_algorithm_change()
        self.on_kind_change()

    # ------------------------------------------------------------------ layout

    def build_controls(self) -> None:
        """Left side: the array, the algorithm and the actions."""
        side = ttk.Frame(self.root, padding=12)
        side.grid(row=0, column=0, sticky="ns")

        box = ttk.LabelFrame(side, text="1. Array", padding=10)
        box.pack(fill="x")
        for kind in lab.KINDS + [CUSTOM]:
            ttk.Radiobutton(box, text=kind, value=kind, variable=self.kind,
                            command=self.on_kind_change).pack(anchor="w")

        row = ttk.Frame(box)
        row.pack(fill="x", pady=(8, 0))
        ttk.Label(row, text="Size n:").pack(side="left")
        self.size_buttons = []
        for size in lab.SIZES:
            button = ttk.Radiobutton(row, text=str(size), value=size, variable=self.size,
                                     command=self.update_array)
            button.pack(side="left", padx=(6, 0))
            self.size_buttons.append(button)

        row = ttk.Frame(box)
        row.pack(fill="x", pady=(8, 0))
        ttk.Label(row, text="Random seed:").pack(side="left")
        self.seed_entry = ttk.Entry(row, textvariable=self.seed, width=10)
        self.seed_entry.pack(side="left", padx=(6, 0))

        ttk.Label(box, text="Custom numbers (spaces or commas):").pack(anchor="w", pady=(8, 0))
        self.custom_entry = ttk.Entry(box, textvariable=self.custom, width=36)
        self.custom_entry.pack(fill="x")

        ttk.Button(box, text="Set array", command=self.update_array).pack(fill="x", pady=(8, 0))
        for entry in (self.seed_entry, self.custom_entry):
            entry.bind("<Return>", lambda event: self.update_array())

        box = ttk.LabelFrame(side, text="2. One algorithm", padding=10)
        box.pack(fill="x", pady=(12, 0))
        ttk.Label(box, text="Algorithm:").pack(anchor="w")
        menu = ttk.Combobox(box, textvariable=self.algorithm, state="readonly",
                            values=list(self.file_names))
        menu.pack(fill="x")
        menu.bind("<<ComboboxSelected>>", lambda event: self.on_algorithm_change())
        ttk.Label(box, text="Input:").pack(anchor="w", pady=(8, 0))
        self.input_menu = ttk.Combobox(box, textvariable=self.input_choice, state="readonly")
        self.input_menu.pack(fill="x")
        ttk.Button(box, text="Run", command=lambda: self.run_one(trace=False)).pack(
            fill="x", pady=(10, 0))
        ttk.Button(box, text="Run with trace", command=lambda: self.run_one(trace=True)).pack(
            fill="x", pady=(4, 0))

        box = ttk.LabelFrame(side, text="3. All algorithms", padding=10)
        box.pack(fill="x", pady=(12, 0))
        ttk.Button(box, text="Run all on the current array", command=self.run_all).pack(fill="x")
        ttk.Button(box, text="Results table (n = 10, 100, 1000)",
                   command=self.run_experiments).pack(fill="x", pady=(4, 0))

    def build_output(self) -> None:
        """Right side: the current array, then the Details and Table tabs."""
        area = ttk.Frame(self.root, padding=(0, 12, 12, 12))
        area.grid(row=0, column=1, sticky="nsew")
        area.columnconfigure(0, weight=1)
        area.rowconfigure(1, weight=1)

        array_label = ttk.Label(area, textvariable=self.array_text, wraplength=700)
        array_label.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        area.bind("<Configure>",
                  lambda event: array_label.configure(wraplength=max(event.width - 20, 200)))

        self.tabs = ttk.Notebook(area)
        self.tabs.grid(row=1, column=0, sticky="nsew")

        self.details_tab = ttk.Frame(self.tabs)
        self.tabs.add(self.details_tab, text="Details")
        self.details = tk.Text(self.details_tab, wrap="none", font="TkFixedFont",
                               state="disabled", padx=10, pady=10)
        self.add_scrollbars(self.details_tab, self.details, horizontal=True)

        self.table_tab = ttk.Frame(self.tabs)
        self.tabs.add(self.table_tab, text="Table")
        columns = {"algorithm": ("Algorithm", 180, "w"), "kind": ("Input Kind", 120, "w"),
                   "n": ("n", 70, "e"), "comparisons": ("Comparisons", 170, "e")}
        self.table = ttk.Treeview(self.table_tab, columns=list(columns), show="headings")
        for column, (title, width, anchor) in columns.items():
            self.table.heading(column, text=title, anchor=anchor)
            self.table.column(column, width=width, anchor=anchor)
        self.table.tag_configure("shaded", background="#e8eef7")
        self.add_scrollbars(self.table_tab, self.table, horizontal=False)

        ttk.Label(area, textvariable=self.message).grid(row=2, column=0, sticky="ew", pady=(8, 0))

    @staticmethod
    def add_scrollbars(frame: ttk.Frame, widget, horizontal: bool) -> None:
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        widget.grid(row=0, column=0, sticky="nsew")
        bar = ttk.Scrollbar(frame, orient="vertical", command=widget.yview)
        bar.grid(row=0, column=1, sticky="ns")
        widget.configure(yscrollcommand=bar.set)
        if horizontal:
            bar = ttk.Scrollbar(frame, orient="horizontal", command=widget.xview)
            bar.grid(row=1, column=0, sticky="ew")
            widget.configure(xscrollcommand=bar.set)

    # ------------------------------------------------------------------- array

    def on_kind_change(self) -> None:
        """Enable only the fields that matter for this kind, then build the array."""
        kind = self.kind.get()
        for button in self.size_buttons:
            button.configure(state="disabled" if kind == CUSTOM else "normal")
        self.seed_entry.configure(state="normal" if kind == "Random" else "disabled")
        self.custom_entry.configure(state="normal" if kind == CUSTOM else "disabled")
        self.update_array()

    def update_array(self) -> bool:
        """Build the array from the fields. Return False if a field is invalid."""
        kind = self.kind.get()
        try:
            if kind == CUSTOM:
                data = lab.parse_array(self.custom.get())
            elif kind == "Random":
                data = lab.generate_array(kind, self.size.get(), self.read_seed())
            else:
                data = lab.generate_array(kind, self.size.get())
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error), parent=self.root)
            return False
        self.data, self.data_kind = data, kind
        self.array_text.set(f"Current array: {kind}, n = {len(data)}: {lab.format_array(data)}")
        self.message.set("Array ready.")
        return True

    def read_seed(self) -> int:
        text = self.seed.get().strip()
        if not text:
            self.seed.set(str(lab.DEFAULT_SEED))
            return lab.DEFAULT_SEED
        try:
            return int(text)
        except ValueError:
            raise ValueError(f"Random seed: '{text}' is not a whole number.") from None

    # ----------------------------------------------------------------- actions

    def on_algorithm_change(self) -> None:
        """Offer the test inputs that belong to the chosen algorithm."""
        tests = lab.TEST_INPUTS[self.file_names[self.algorithm.get()]]
        self.input_menu.configure(values=[CURRENT_ARRAY] + [label for label, _ in tests])
        self.input_choice.set(CURRENT_ARRAY)

    def run_one(self, trace: bool) -> None:
        """Run the chosen algorithm and show its result in the Details tab."""
        file_name = self.file_names[self.algorithm.get()]
        label = self.input_choice.get()
        if label == CURRENT_ARRAY:
            if not self.update_array():  # also picks up text typed but not yet set
                return
            data, kind = self.data, self.data_kind
        else:
            data, kind = dict(lab.TEST_INPUTS[file_name])[label], "Test input"

        if trace and len(data) > lab.LONG_TRACE:
            trace = messagebox.askyesno(
                "Long trace", f"n = {len(data)} gives a very long trace. Show it?",
                parent=self.root)

        module = self.algorithms[file_name]
        result = lab.run_algorithm(module, data, kind, trace)
        lines = [f"--- {result['algorithm']} ---", f"Input       : {lab.format_array(data)}"]
        if result["status"] != "OK":
            lines.append(f"Status      : {result['status']}")
        else:
            for number, step in enumerate(result["trace"], start=1):
                lines.append(shorten(f"  Step {number}: {step}"))
            lines.append(f"Output      : {lab.format_array(result['sorted_array'])}")
            lines.append(f"Comparisons : {lab.format_comparisons(result)}")
            lines += ["", "Notes:", module.NOTES]
        self.show_details("\n".join(lines))
        self.message.set(f"{result['algorithm']}: {result['status']}")

    def run_all(self) -> None:
        """Run every algorithm on the current array."""
        if self.update_array():
            self.show_table(lab.run_all(self.algorithms, self.data, self.data_kind),
                            f"All algorithms on: {self.data_kind}, n = {len(self.data)}.")

    def run_experiments(self) -> None:
        """Run every algorithm on every kind and size."""
        self.message.set("Running all sizes...")
        self.root.update_idletasks()
        self.show_table(lab.run_experiments(self.algorithms),
                        f"Random arrays use seed {lab.DEFAULT_SEED}.")

    # ----------------------------------------------------------------- display

    def show_details(self, text: str) -> None:
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", text)
        self.details.configure(state="disabled")
        self.tabs.select(self.details_tab)

    def show_table(self, results: list[dict], message: str) -> None:
        """Fill the Table tab, shading every second algorithm."""
        self.table.delete(*self.table.get_children())
        names = list(self.file_names)
        for result in results:
            tags = ("shaded",) if names.index(result["algorithm"]) % 2 else ()
            self.table.insert("", "end", tags=tags, values=(
                result["algorithm"], result["kind"], result["n"],
                lab.format_comparisons(result)))
        errors = [f"{r['algorithm']} ({r['kind']}, n = {r['n']}): {r['status']}"
                  for r in results if r["status"] not in ("OK", lab.NOT_IMPLEMENTED)]
        self.message.set("\n".join([message] + errors))
        self.tabs.select(self.table_tab)


def main() -> None:
    sys.setrecursionlimit(max(sys.getrecursionlimit(), lab.RECURSION_LIMIT))
    algorithms = lab.load_algorithms()
    root = tk.Tk()
    missing = [f"{name}.py" for name in lab.ALGORITHM_FILES if name not in algorithms]
    if missing:
        messagebox.showwarning("Files not loaded", "Cannot load: " + ", ".join(missing)
                               + "\nThe terminal shows the reason.", parent=root)
    if not algorithms:
        root.destroy()
        return
    SortingLabApp(root, algorithms)
    root.mainloop()


if __name__ == "__main__":
    main()
