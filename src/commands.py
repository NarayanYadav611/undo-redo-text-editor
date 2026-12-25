"""Reversible command classes for the command-based text editor."""

from __future__ import annotations

from abc import ABC, abstractmethod


def validate_insert_args(doc_length: int, position: int, text: str) -> None:
    """Validate arguments for an insert operation."""
    if isinstance(position, bool) or not isinstance(position, int):
        raise ValueError("Position must be an integer.")
    if not isinstance(text, str):
        raise ValueError("Inserted text must be a string.")
    if position < 0 or position > doc_length:
        raise ValueError(
            f"Insert position {position} out of bounds for document length {doc_length}."
        )


def validate_range_args(doc_length: int, position: int, length: int) -> None:
    """Validate position and length for delete or replace operations."""
    if isinstance(position, bool) or not isinstance(position, int):
        raise ValueError("Position must be an integer.")
    if isinstance(length, bool) or not isinstance(length, int):
        raise ValueError("Length must be an integer.")
    if position < 0 or position > doc_length:
        raise ValueError(
            f"Position {position} out of bounds for document length {doc_length}."
        )
    if length < 0:
        raise ValueError(f"Length {length} cannot be negative.")
    if position + length > doc_length:
        raise ValueError(
            f"Range [{position}, {position + length}) exceeds document length {doc_length}."
        )


class Command(ABC):
    """Abstract base class for reversible text editing commands."""

    @abstractmethod
    def execute(self, document: str) -> str:
        """Apply the command to the document and return the updated text."""

    @abstractmethod
    def undo(self, document: str) -> str:
        """Reverse the command on the document and return the restored text."""

    def redo(self, document: str) -> str:
        """Reapply the command to the document."""
        return self.execute(document)


class InsertCommand(Command):
    """Inserts text at a given character position."""

    def __init__(self, position: int, text: str) -> None:
        self.position = position
        self.text = text

    def execute(self, document: str) -> str:
        validate_insert_args(len(document), self.position, self.text)
        return document[: self.position] + self.text + document[self.position :]

    def undo(self, document: str) -> str:
        end_pos = self.position + len(self.text)
        return document[: self.position] + document[end_pos:]


class DeleteCommand(Command):
    """Deletes a slice of text and stores it for reversal."""

    def __init__(self, position: int, length: int) -> None:
        self.position = position
        self.length = length
        self.deleted_text: str = ""

    def execute(self, document: str) -> str:
        validate_range_args(len(document), self.position, self.length)
        end_pos = self.position + self.length
        self.deleted_text = document[self.position : end_pos]
        return document[: self.position] + document[end_pos:]

    def undo(self, document: str) -> str:
        return document[: self.position] + self.deleted_text + document[self.position :]


class ReplaceCommand(Command):
    """Replaces a slice of text and stores both original and replacement text."""

    def __init__(self, position: int, length: int, new_text: str) -> None:
        self.position = position
        self.length = length
        self.new_text = new_text
        self.original_text: str = ""

    def execute(self, document: str) -> str:
        validate_range_args(len(document), self.position, self.length)
        if not isinstance(self.new_text, str):
            raise ValueError("Replacement text must be a string.")
        end_pos = self.position + self.length
        self.original_text = document[self.position : end_pos]
        return document[: self.position] + self.new_text + document[end_pos:]

    def undo(self, document: str) -> str:
        end_pos = self.position + len(self.new_text)
        return document[: self.position] + self.original_text + document[end_pos:]


class CompoundCommand(Command):
    """Groups multiple commands into one atomic undo/redo transaction."""

    def __init__(self, commands: list[Command]) -> None:
        if not commands:
            raise ValueError("CompoundCommand requires at least one command.")
        self.commands = list(commands)

    def execute(self, document: str) -> str:
        current = document
        executed: list[Command] = []
        try:
            for cmd in self.commands:
                current = cmd.execute(current)
                executed.append(cmd)
        except Exception:
            # Roll back any sub-commands that already ran so state stays consistent.
            for cmd in reversed(executed):
                current = cmd.undo(current)
            raise
        return current

    def undo(self, document: str) -> str:
        current = document
        for cmd in reversed(self.commands):
            current = cmd.undo(current)
        return current

    def redo(self, document: str) -> str:
        current = document
        for cmd in self.commands:
            current = cmd.redo(current)
        return current
