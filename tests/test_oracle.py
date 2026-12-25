"""Independent reference oracle validation with deterministic random seeds."""

import random
import pytest

from src.command_editor import CommandEditor
from src.snapshot_editor import SnapshotEditor


class ReferenceOracle:
    """Simple timeline-list oracle storing every reachable document state."""

    def __init__(self, initial_text: str = "") -> None:
        self.timeline: list[str] = [initial_text]
        self.cursor: int = 0

    @property
    def text(self) -> str:
        return self.timeline[self.cursor]

    def _commit(self, new_doc: str) -> str:
        # Discard any redo branch ahead of cursor
        self.timeline = self.timeline[: self.cursor + 1]
        self.timeline.append(new_doc)
        self.cursor += 1
        return new_doc

    def insert(self, pos: int, txt: str) -> str:
        doc = self.text
        return self._commit(doc[:pos] + txt + doc[pos:])

    def delete(self, pos: int, length: int) -> str:
        doc = self.text
        return self._commit(doc[:pos] + doc[pos + length :])

    def replace(self, pos: int, length: int, new_txt: str) -> str:
        doc = self.text
        return self._commit(doc[:pos] + new_txt + doc[pos + length :])

    def apply_compound(self, ops: list[tuple]) -> str:
        doc = self.text
        for op in ops:
            kind = op[0]
            if kind == "insert":
                doc = doc[: op[1]] + op[2] + doc[op[1] :]
            elif kind == "delete":
                doc = doc[: op[1]] + doc[op[1] + op[2] :]
            elif kind == "replace":
                doc = doc[: op[1]] + op[3] + doc[op[1] + op[2] :]
        return self._commit(doc)

    def undo(self) -> bool:
        if self.cursor == 0:
            return False
        self.cursor -= 1
        return True

    def redo(self) -> bool:
        if self.cursor == len(self.timeline) - 1:
            return False
        self.cursor += 1
        return True


def _random_token(rng: random.Random, max_len: int = 8) -> str:
    alphabet = "abcdefghijklmnopqrstuvwxyz0123456789 "
    length = rng.randint(1, max_len)
    return "".join(rng.choice(alphabet) for _ in range(length))


def _apply_random_op(rng: random.Random, doc_len: int) -> tuple:
    op_type = rng.choice(["insert", "delete", "replace"])
    if doc_len == 0 or op_type == "insert":
        pos = rng.randint(0, doc_len)
        return ("insert", pos, _random_token(rng))
    pos = rng.randint(0, doc_len - 1)
    length = rng.randint(1, min(6, doc_len - pos))
    if op_type == "delete":
        return ("delete", pos, length)
    return ("replace", pos, length, _random_token(rng))


@pytest.mark.parametrize("seed", [42, 101, 2026, 777, 9999])
def test_randomized_sequences_match_oracle(seed: int):
    rng = random.Random(seed)
    initial = _random_token(rng, 20)

    oracle = ReferenceOracle(initial)
    snap = SnapshotEditor(initial)
    cmd = CommandEditor(initial)

    for step in range(250):
        action = rng.choices(
            ["insert", "delete", "replace", "compound", "undo", "redo"],
            weights=[25, 15, 15, 10, 20, 15],
            k=1,
        )[0]

        if action in ("insert", "delete", "replace"):
            doc_len = len(oracle.text)
            if doc_len == 0 or action == "insert":
                pos = rng.randint(0, doc_len)
                tok = _random_token(rng)
                oracle.insert(pos, tok)
                snap.insert(pos, tok)
                cmd.insert(pos, tok)
            elif action == "delete":
                pos = rng.randint(0, doc_len - 1)
                length = rng.randint(1, min(6, doc_len - pos))
                oracle.delete(pos, length)
                snap.delete(pos, length)
                cmd.delete(pos, length)
            else:
                pos = rng.randint(0, doc_len - 1)
                length = rng.randint(1, min(6, doc_len - pos))
                tok = _random_token(rng)
                oracle.replace(pos, length, tok)
                snap.replace(pos, length, tok)
                cmd.replace(pos, length, tok)

        elif action == "compound":
            ops = []
            sim_len = len(oracle.text)
            for _ in range(rng.randint(2, 4)):
                op = _apply_random_op(rng, sim_len)
                ops.append(op)
                if op[0] == "insert":
                    sim_len += len(op[2])
                elif op[0] == "delete":
                    sim_len -= op[2]
                else:
                    sim_len = sim_len - op[2] + len(op[3])
            oracle.apply_compound(ops)
            snap.apply_compound(ops)
            cmd.apply_compound(ops)

        elif action == "undo":
            res_o = oracle.undo()
            res_s = snap.undo()
            res_c = cmd.undo()
            assert res_s == res_o, f"Step {step}: Snapshot undo return mismatch"
            assert res_c == res_o, f"Step {step}: Command undo return mismatch"

        elif action == "redo":
            res_o = oracle.redo()
            res_s = snap.redo()
            res_c = cmd.redo()
            assert res_s == res_o, f"Step {step}: Snapshot redo return mismatch"
            assert res_c == res_o, f"Step {step}: Command redo return mismatch"

        assert snap.text == oracle.text, f"Step {step}: Snapshot text mismatch"
        assert cmd.text == oracle.text, f"Step {step}: Command text mismatch"
