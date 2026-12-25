# Case Study 27: Undo and Redo for a Text Editor

## 1. Project Overview
This project implements and evaluates **Undo and Redo** functionality for a text editor in Python as **Data Structures and Algorithms (DSA) Case Study 27**. It compares a baseline **Full Document Snapshot** approach (`SnapshotEditor`) against a primary **Reversible Command Stack** approach (`CommandEditor`) across correctness, edge cases, theoretical complexity, and empirical benchmarks.

- **GitHub Repository:** https://github.com/NarayanYadav611/undo-redo-text-editor

---

## 2. Problem Statement
A text editor must support inserting, deleting, and replacing text, as well as undoing and redoing edits while preserving the exact chronological order of user actions. Performing a new edit after one or more undo operations must invalidate (clear) the redo history so the editing timeline remains consistent.

---

## 3. Objectives
- Formalize text editor undo/redo as a two-stack state machine with explicit correctness invariants.
- Implement both Approach A (**Full Document Snapshots**) and Approach B (**Reversible Command Stacks**).
- Support single-step edits (`insert`, `delete`, `replace`) and atomic **compound operations**.
- Validate correctness using unit tests, boundary tests, and an independent randomized oracle.
- Benchmark latency, total execution time, and peak memory across `1 KB` to `1 MB` documents and `100` to `5,000` operations.

---

## 4. DSA Concepts Used
- **Stack Data Structure (LIFO):** Both `undo_stack` and `redo_stack` use Python `list` with `O(1)` amortized `append()` (push) and `O(1)` `pop()`.
- **Command Pattern (Reversible Commands):** Encapsulates each edit with the minimal metadata needed for exact reversal (`InsertCommand`, `DeleteCommand`, `ReplaceCommand`, `CompoundCommand`).
- **Two-Stack Timeline Management:** Undo moves items from `undo_stack` to `redo_stack`; Redo moves items back; a new edit clears `redo_stack`.

---

## 5. Explanation of Both Approaches

### Approach A: Full Document Snapshots (`SnapshotEditor` – Baseline)
- Saves a complete copy of the current document string onto `_undo_stack` before every edit and clears `_redo_stack`.
- **Undo / Redo** pops a saved snapshot and swaps references in `O(1)` time.
- Simple to implement, but storing a full document per edit consumes `O(m · n)` memory for `m` edits on a document of length `n`.

### Approach B: Reversible Command Stacks (`CommandEditor` – Primary)
- Pushes lightweight command objects onto `_undo_stack` storing only the edit position and affected text slice (`k << n`).
- `CompoundCommand` groups multiple edits into one atomic transaction: **Undo** reverses sub-commands in **reverse order**, and **Redo** reapplies them in **original order**. If a sub-command fails, already-executed sub-commands are rolled back.
- History storage grows as `O(m · k)`, saving orders of magnitude of memory on large documents.

---

## 6. Project Architecture and Folder Structure
```text
undo-redo-text-editor/
├── main.py                              # Terminal demonstration of both editors
├── requirements.txt                     # Python dependencies
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── commands.py                      # Command, Insert, Delete, Replace, CompoundCommand
│   ├── snapshot_editor.py               # Approach A: SnapshotEditor
│   └── command_editor.py                # Approach B: CommandEditor
├── tests/
│   ├── test_snapshot_editor.py          # Unit tests for SnapshotEditor
│   ├── test_command_editor.py           # Unit tests for CommandEditor
│   ├── test_edge_cases.py               # Boundary, empty-history, and error tests
│   └── test_oracle.py                   # Independent timeline oracle (5 random seeds)
├── benchmarks/
│   ├── benchmark.py                     # Reproducible timing & tracemalloc suite
│   ├── benchmark_results.csv            # Raw aggregated CSV results
│   ├── benchmark_analysis.py            # Graph generator
│   └── generate_reports.py              # Academic PDF generator
├── graphs/                              # Generated PNG plots
├── docs/
│   ├── Pseudocode.md                    # Language-independent pseudocode
│   ├── Algorithm_Design_Document.pdf
│   ├── Test_Cases_and_Expected_Outputs.pdf
│   ├── Benchmark_Analysis_Report.pdf
│   └── Viva_Preparation.pdf
├── presentation/
│   ├── Case_Study_27_Presentation.pptx  # 4-slide presentation
│   └── generate_presentation.py
├── screenshots/                         # Actual terminal execution screenshots
└── submission/
    └── DSA_Case_Study_27_Undo_Redo_Text_Editor.pdf
```

---

## 7. Algorithms and Pseudocode
See [docs/Pseudocode.md](docs/Pseudocode.md) for the complete language-independent pseudocode covering `CommandInsert`, `CommandDelete`, `CommandReplace`, `CommandUndo`, `CommandRedo`, `CompoundExecute`, `CompoundUndo`, and `SnapshotEdit`/`SnapshotUndo`/`SnapshotRedo`.

---

## 8. Time and Space Complexity
> **Note on Python String Immutability:** Python strings (`str`) are immutable, so creating a modified string via slicing requires `O(n)` time in both approaches.

| Operation / Metric | Approach A: `SnapshotEditor` | Approach B: `CommandEditor` |
| --- | --- | --- |
| Insert / Delete / Replace Time | `O(n)` string slice + `O(1)` push | `O(n)` string slice + `O(1)` push |
| Undo / Redo Time | `O(1)` reference swap | `O(n)` string reconstruction |
| Compound Operation (`c` edits) | `O(c · n)` | `O(c · n)` |
| History Space per Edit | `O(n)` full document copy | `O(k)` affected slice + metadata |
| Total History Space (`m` edits) | `O(m · n)` | `O(m · k)` where `k << n` |

---

## 9. Installation Instructions
```bash
git clone https://github.com/NarayanYadav611/undo-redo-text-editor.git
cd undo-redo-text-editor
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
```

---

## 10. Execution Instructions
```bash
# Run the terminal demonstration
python3 main.py

# Run all automated tests
python3 -m pytest -v

# Run benchmarks and regenerate graphs
python3 benchmarks/benchmark.py
python3 benchmarks/benchmark_analysis.py
```

---

## 11. Sample Input and Output
Running `python3 main.py` executes the following sequence on both `SnapshotEditor` and `CommandEditor`:
```text
[1. Initial text]                                    -> 'Hello'
[2. Insert " World" at pos 5]                        -> 'Hello World'
[   Insert "!" at pos 11]                            -> 'Hello World!'
[3. Delete 6 chars at pos 5]                         -> 'Hello!'
[   Undo delete]                                     -> 'Hello World!'
[4. Replace "World" with "Python" at pos 6]          -> 'Hello Python!'
[5. Undo replace]                                    -> 'Hello World!'
[   Undo insert '!']                                 -> 'Hello World'
[6. Redo insert '!']                                 -> 'Hello World!'
[   Undo insert '!' again before branching]          -> 'Hello World'
[7 & 8. New edit after undo: Insert " Narayan"]      -> 'Hello World Narayan' (Redo stack: 0)
[9. Compound action (prefix + replace + suffix)]     -> '>>> Hi World Narayan [Done]'
[   Single Undo of compound action]                  -> 'Hello World Narayan'
[   Single Redo of compound action]                  -> '>>> Hi World Narayan [Done]'

Verification: Both editors produced identical final document state.
```

---

## 12. Testing and Verification Results
- **Automated Test Suite (`python3 -m pytest -v`):** **`40 passed`**, `0 failed` in `0.02s`.
- **Test Coverage:** Basic insert/delete/replace, single & multi-step undo/redo, empty-stack safety, redo clearing on new edit, repeated undo-redo toggling, compound operations & rollback, boundary positions, invalid arguments (`ValueError`), large documents (`100 KB`), and **5 randomized oracle seeds** (`42, 101, 2026, 777, 9999`) of `250` mixed operations each confirming `100%` state equivalence.

---

## 13. Comparison of Both Approaches (Actual Benchmark Results)
Measured on macOS (`arm64`), Python `3.14.6`, `5` repeats per configuration (`time.perf_counter()` + `tracemalloc`):

| Workload | Metric | `SnapshotEditor` | `CommandEditor` |
| --- | --- | --- | --- |
| `1 MB`, `500` ops | Peak Memory | `252.87 MB` | **`3.05 MB`** (`82.9×` less) |
| `1 MB`, `500` ops | History Storage | `257,691.44 KB` | **`29.46 KB`** |
| `1 MB`, `500` ops | Total Execution Time | `28.93 ms` | `49.79 ms` |
| `1 MB`, `500` ops | Avg Undo / Redo Latency | `0.35 µs` / `0.37 µs` | `91.10 µs` / `110.03 µs` |
| `100 KB`, `5,000` ops | Peak Memory | `258.62 MB` | **`0.78 MB`** (`329×` less) |

---

## 14. Conclusion
Both approaches produce identical document states, but **Approach B (`CommandEditor`)** is the preferred architecture for real-world text editors because its history memory scales with the size of edits `O(m · k)` rather than the full document size `O(m · n)`, reducing peak memory by `82.9×` on `1 MB` documents while keeping undo/redo latency under `0.11 ms`.
