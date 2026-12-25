"""Reproducible benchmark suite comparing SnapshotEditor and CommandEditor."""

from __future__ import annotations

import csv
import gc
import os
import random
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

# Allow running directly as `python benchmarks/benchmark.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.command_editor import CommandEditor
from src.commands import CompoundCommand, DeleteCommand, InsertCommand, ReplaceCommand
from src.snapshot_editor import SnapshotEditor


DOCUMENT_SIZES = {
    "1KB": 1024,
    "10KB": 10 * 1024,
    "100KB": 100 * 1024,
    "500KB": 500 * 1024,
    "1MB": 1024 * 1024,
}

OPERATION_COUNTS = [100, 500, 1000, 5000]
REPEATS = 5
SEED_BASE = 2700


def generate_initial_document(size_bytes: int, seed: int = 42) -> str:
    """Create a deterministic ASCII document of exact character length."""
    rng = random.Random(seed)
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 \n"
    chunk = "".join(rng.choice(alphabet) for _ in range(min(size_bytes, 4096)))
    repeats = (size_bytes // len(chunk)) + 1
    return (chunk * repeats)[:size_bytes]


def generate_workload(
    initial_len: int, num_ops: int, seed: int, compound_mode: bool = False
) -> list[tuple]:
    """Generate a deterministic sequence of realistic editor operations."""
    rng = random.Random(seed)
    ops: list[tuple] = []
    len_timeline: list[int] = [initial_len]
    cursor = 0

    for _ in range(num_ops):
        undo_avail = cursor
        redo_avail = (len(len_timeline) - 1) - cursor

        choices = ["edit"]
        weights = [65]
        if undo_avail > 0:
            choices.append("undo")
            weights.append(22)
        if redo_avail > 0:
            choices.append("redo")
            weights.append(13)

        action = rng.choices(choices, weights=weights, k=1)[0]

        if action == "undo":
            ops.append(("undo",))
            cursor -= 1
            continue

        if action == "redo":
            ops.append(("redo",))
            cursor += 1
            continue

        cur_len = len_timeline[cursor]
        if compound_mode:
            sub_ops = []
            sim_len = cur_len
            for _ in range(3):
                op, sim_len = _random_single_edit(rng, sim_len)
                sub_ops.append(op)
            new_len = sim_len
            ops.append(("compound", sub_ops))
        else:
            op, new_len = _random_single_edit(rng, cur_len)
            ops.append(op)

        len_timeline = len_timeline[: cursor + 1]
        len_timeline.append(new_len)
        cursor += 1

    return ops


def _random_single_edit(rng: random.Random, cur_len: int) -> tuple[tuple, int]:
    """Create a single small edit (insert, delete, or replace) on a document."""
    kind = rng.choice(["insert", "delete", "replace"])
    if cur_len < 16 or kind == "insert":
        pos = rng.randint(0, cur_len)
        text = "edit_" + str(rng.randint(100, 999))
        return ("insert", pos, text), cur_len + len(text)
    if kind == "delete":
        pos = rng.randint(0, cur_len - 8)
        length = rng.randint(1, 8)
        return ("delete", pos, length), cur_len - length
    pos = rng.randint(0, cur_len - 8)
    length = rng.randint(1, 8)
    new_text = "rep_" + str(rng.randint(10, 99))
    return ("replace", pos, length, new_text), cur_len - length + len(new_text)


def estimate_history_bytes(editor) -> int:
    """Estimate memory used by undo and redo history entries in bytes."""
    total = sys.getsizeof(editor._undo_stack) + sys.getsizeof(editor._redo_stack)
    if isinstance(editor, SnapshotEditor):
        for snap in editor._undo_stack:
            total += sys.getsizeof(snap)
        for snap in editor._redo_stack:
            total += sys.getsizeof(snap)
        return total

    def cmd_size(cmd) -> int:
        size = sys.getsizeof(cmd)
        if isinstance(cmd, InsertCommand):
            size += sys.getsizeof(cmd.text)
        elif isinstance(cmd, DeleteCommand):
            size += sys.getsizeof(cmd.deleted_text)
        elif isinstance(cmd, ReplaceCommand):
            size += sys.getsizeof(cmd.new_text) + sys.getsizeof(cmd.original_text)
        elif isinstance(cmd, CompoundCommand):
            size += sys.getsizeof(cmd.commands)
            for sub in cmd.commands:
                size += cmd_size(sub)
        return size

    for cmd in editor._undo_stack:
        total += cmd_size(cmd)
    for cmd in editor._redo_stack:
        total += cmd_size(cmd)
    return total


def run_single_trial(editor_cls, initial_doc: str, workload: list[tuple]) -> dict:
    """Execute one timed and memory-traced trial for a single editor."""
    gc.collect()
    tracemalloc.start()

    # Setup phase (excluded from operation timing)
    editor = editor_cls(initial_doc)

    edit_times: list[float] = []
    undo_times: list[float] = []
    redo_times: list[float] = []

    t_total_start = time.perf_counter()
    for op in workload:
        kind = op[0]
        t0 = time.perf_counter()
        if kind == "insert":
            editor.insert(op[1], op[2])
            edit_times.append(time.perf_counter() - t0)
        elif kind == "delete":
            editor.delete(op[1], op[2])
            edit_times.append(time.perf_counter() - t0)
        elif kind == "replace":
            editor.replace(op[1], op[2], op[3])
            edit_times.append(time.perf_counter() - t0)
        elif kind == "compound":
            editor.apply_compound(op[1])
            edit_times.append(time.perf_counter() - t0)
        elif kind == "undo":
            editor.undo()
            undo_times.append(time.perf_counter() - t0)
        elif kind == "redo":
            editor.redo()
            redo_times.append(time.perf_counter() - t0)
    t_total_end = time.perf_counter()

    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    history_entries = editor.undo_count() + editor.redo_count()
    history_bytes = estimate_history_bytes(editor)

    return {
        "final_text": editor.text,
        "total_ms": (t_total_end - t_total_start) * 1000.0,
        "avg_edit_ms": (statistics.mean(edit_times) * 1000.0) if edit_times else 0.0,
        "avg_undo_ms": (statistics.mean(undo_times) * 1000.0) if undo_times else 0.0,
        "avg_redo_ms": (statistics.mean(redo_times) * 1000.0) if redo_times else 0.0,
        "peak_memory_mb": peak_bytes / (1024.0 * 1024.0),
        "history_entries": history_entries,
        "history_kb": history_bytes / 1024.0,
    }


def benchmark_scenario(
    suite_name: str,
    doc_label: str,
    doc_bytes: int,
    op_count: int,
    compound_mode: bool = False,
) -> list[dict]:
    """Run REPEATS trials for both editors and verify identical final state."""
    initial_doc = generate_initial_document(doc_bytes, seed=42)
    rows: list[dict] = []

    snap_trials = []
    cmd_trials = []

    for r in range(REPEATS):
        workload = generate_workload(
            len(initial_doc), op_count, seed=SEED_BASE + r, compound_mode=compound_mode
        )
        res_s = run_single_trial(SnapshotEditor, initial_doc, workload)
        res_c = run_single_trial(CommandEditor, initial_doc, workload)

        if res_s["final_text"] != res_c["final_text"]:
            raise AssertionError(
                f"Equivalence check failed for {suite_name} {doc_label} {op_count} repeat {r}!"
            )

        snap_trials.append(res_s)
        cmd_trials.append(res_c)

    for approach_name, trials in [
        ("SnapshotEditor", snap_trials),
        ("CommandEditor", cmd_trials),
    ]:
        rows.append(
            {
                "suite": suite_name,
                "approach": approach_name,
                "doc_label": doc_label,
                "doc_bytes": doc_bytes,
                "op_count": op_count,
                "repeats": REPEATS,
                "total_ms_mean": round(statistics.mean(t["total_ms"] for t in trials), 4),
                "total_ms_std": round(statistics.stdev(t["total_ms"] for t in trials), 4),
                "avg_edit_ms_mean": round(statistics.mean(t["avg_edit_ms"] for t in trials), 6),
                "avg_undo_ms_mean": round(statistics.mean(t["avg_undo_ms"] for t in trials), 6),
                "avg_undo_ms_std": round(statistics.stdev(t["avg_undo_ms"] for t in trials), 6),
                "avg_redo_ms_mean": round(statistics.mean(t["avg_redo_ms"] for t in trials), 6),
                "avg_redo_ms_std": round(statistics.stdev(t["avg_redo_ms"] for t in trials), 6),
                "peak_memory_mb_mean": round(statistics.mean(t["peak_memory_mb"] for t in trials), 4),
                "peak_memory_mb_std": round(statistics.stdev(t["peak_memory_mb"] for t in trials), 4),
                "history_entries_mean": round(statistics.mean(t["history_entries"] for t in trials), 2),
                "history_kb_mean": round(statistics.mean(t["history_kb"] for t in trials), 2),
            }
        )
    return rows


def main() -> None:
    all_rows: list[dict] = []

    print("Running Suite 1: Operation Count Scaling (100KB document)...")
    for ops in OPERATION_COUNTS:
        print(f"  -> 100KB, {ops} ops")
        all_rows.extend(
            benchmark_scenario("op_scaling", "100KB", DOCUMENT_SIZES["100KB"], ops)
        )

    print("Running Suite 2: Document Size Scaling (500 operations)...")
    for label, size_b in DOCUMENT_SIZES.items():
        print(f"  -> {label}, 500 ops")
        all_rows.extend(
            benchmark_scenario("size_scaling", label, size_b, 500)
        )

    print("Running Suite 3: Compound Operations Workload (100KB, 500 compound ops)...")
    all_rows.extend(
        benchmark_scenario(
            "compound_workload", "100KB", DOCUMENT_SIZES["100KB"], 500, compound_mode=True
        )
    )

    out_path = PROJECT_ROOT / "benchmarks" / "benchmark_results.csv"
    fieldnames = list(all_rows[0].keys())
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Saved {len(all_rows)} aggregated benchmark rows to {out_path}")


if __name__ == "__main__":
    main()
