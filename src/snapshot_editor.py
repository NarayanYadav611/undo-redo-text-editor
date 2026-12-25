"""Approach A (Baseline): Full-document snapshot-based text editor."""

from __future__ import annotations

from .commands import validate_insert_args, validate_range_args


class SnapshotEditor:
    """Text editor that stores complete document snapshots for undo and redo."""

    def __init__(self, initial_text: str = "") -> None:
        if not isinstance(initial_text, str):
            raise ValueError("Initial text must be a string.")
        self._document: str = initial_text
        self._undo_stack: list[str] = []
        self._redo_stack: list[str] = []

    @property
    def text(self) -> str:
        """Return the current document text."""
        return self._document

    def get_text(self) -> str:
        """Return the current document text."""
        return self._document

    def _record_snapshot(self, previous_document: str) -> None:
        """Save a snapshot before an edit and invalidate redo history."""
        self._undo_stack.append(previous_document)
        self._redo_stack.clear()

    def _apply_insert(self, doc: str, position: int, text: str) -> str:
        validate_insert_args(len(doc), position, text)
        return doc[:position] + text + doc[position:]

    def _apply_delete(self, doc: str, position: int, length: int) -> str:
        validate_range_args(len(doc), position, length)
        return doc[:position] + doc[position + length :]

    def _apply_replace(self, doc: str, position: int, length: int, new_text: str) -> str:
        validate_range_args(len(doc), position, length)
        if not isinstance(new_text, str):
            raise ValueError("Replacement text must be a string.")
        return doc[:position] + new_text + doc[position + length :]

    def insert(self, position: int, text: str) -> str:
        """Insert text at position and push the previous document snapshot."""
        updated = self._apply_insert(self._document, position, text)
        self._record_snapshot(self._document)
        self._document = updated
        return self._document

    def delete(self, position: int, length: int) -> str:
        """Delete length characters at position and push the previous snapshot."""
        updated = self._apply_delete(self._document, position, length)
        self._record_snapshot(self._document)
        self._document = updated
        return self._document

    def replace(self, position: int, length: int, new_text: str) -> str:
        """Replace a slice of text and push the previous document snapshot."""
        updated = self._apply_replace(self._document, position, length, new_text)
        self._record_snapshot(self._document)
        self._document = updated
        return self._document

    def apply_compound(self, operations: list[tuple]) -> str:
        """Execute multiple edits atomically under a single snapshot."""
        if not operations:
            raise ValueError("Compound operation requires at least one edit.")
        working_doc = self._document
        for op in operations:
            if not isinstance(op, tuple) or not op:
                raise ValueError(f"Unsupported operation format: {op!r}")
            kind = op[0]
            if kind == "insert" and len(op) == 3:
                working_doc = self._apply_insert(working_doc, op[1], op[2])
            elif kind == "delete" and len(op) == 3:
                working_doc = self._apply_delete(working_doc, op[1], op[2])
            elif kind == "replace" and len(op) == 4:
                working_doc = self._apply_replace(working_doc, op[1], op[2], op[3])
            else:
                raise ValueError(f"Unsupported operation: {op!r}")

        self._record_snapshot(self._document)
        self._document = working_doc
        return self._document

    def undo(self) -> bool:
        """Restore the most recent snapshot. Returns False if history is empty."""
        if not self._undo_stack:
            return False
        self._redo_stack.append(self._document)
        self._document = self._undo_stack.pop()
        return True

    def redo(self) -> bool:
        """Reapply the most recently undone snapshot. Returns False if empty."""
        if not self._redo_stack:
            return False
        self._undo_stack.append(self._document)
        self._document = self._redo_stack.pop()
        return True

    def can_undo(self) -> bool:
        return bool(self._undo_stack)

    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    def undo_count(self) -> int:
        return len(self._undo_stack)

    def redo_count(self) -> int:
        return len(self._redo_stack)
