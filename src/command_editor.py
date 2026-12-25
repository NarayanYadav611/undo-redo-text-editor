"""Approach B (Primary): Reversible command-stack text editor."""

from __future__ import annotations

from .commands import (
    Command,
    CompoundCommand,
    DeleteCommand,
    InsertCommand,
    ReplaceCommand,
)


class CommandEditor:
    """Text editor that stores reversible command objects on undo/redo stacks."""

    def __init__(self, initial_text: str = "") -> None:
        if not isinstance(initial_text, str):
            raise ValueError("Initial text must be a string.")
        self._document: str = initial_text
        self._undo_stack: list[Command] = []
        self._redo_stack: list[Command] = []

    @property
    def text(self) -> str:
        """Return the current document text."""
        return self._document

    def get_text(self) -> str:
        """Return the current document text."""
        return self._document

    def _execute_command(self, command: Command) -> str:
        """Execute a command, push it to undo stack, and clear redo history."""
        self._document = command.execute(self._document)
        self._undo_stack.append(command)
        self._redo_stack.clear()
        return self._document

    def insert(self, position: int, text: str) -> str:
        """Insert text at position using an InsertCommand."""
        return self._execute_command(InsertCommand(position, text))

    def delete(self, position: int, length: int) -> str:
        """Delete length characters at position using a DeleteCommand."""
        return self._execute_command(DeleteCommand(position, length))

    def replace(self, position: int, length: int, new_text: str) -> str:
        """Replace a slice of text using a ReplaceCommand."""
        return self._execute_command(ReplaceCommand(position, length, new_text))

    def apply_compound(self, operations: list[tuple]) -> str:
        """Group multiple edits into one atomic CompoundCommand."""
        if not operations:
            raise ValueError("Compound operation requires at least one edit.")
        commands: list[Command] = []
        for op in operations:
            if not isinstance(op, tuple) or not op:
                raise ValueError(f"Unsupported operation format: {op!r}")
            kind = op[0]
            if kind == "insert" and len(op) == 3:
                commands.append(InsertCommand(op[1], op[2]))
            elif kind == "delete" and len(op) == 3:
                commands.append(DeleteCommand(op[1], op[2]))
            elif kind == "replace" and len(op) == 4:
                commands.append(ReplaceCommand(op[1], op[2], op[3]))
            else:
                raise ValueError(f"Unsupported operation: {op!r}")
        return self._execute_command(CompoundCommand(commands))

    def undo(self) -> bool:
        """Reverse the most recent command and move it to the redo stack."""
        if not self._undo_stack:
            return False
        command = self._undo_stack.pop()
        self._document = command.undo(self._document)
        self._redo_stack.append(command)
        return True

    def redo(self) -> bool:
        """Reapply the most recently undone command and move it to undo stack."""
        if not self._redo_stack:
            return False
        command = self._redo_stack.pop()
        self._document = command.redo(self._document)
        self._undo_stack.append(command)
        return True

    def can_undo(self) -> bool:
        return bool(self._undo_stack)

    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    def undo_count(self) -> int:
        return len(self._undo_stack)

    def redo_count(self) -> int:
        return len(self._redo_stack)
