"""Boundary, error-handling, and scale edge-case tests for both editors."""

import pytest

from src.command_editor import CommandEditor
from src.snapshot_editor import SnapshotEditor

EDITOR_CLASSES = [SnapshotEditor, CommandEditor]


@pytest.mark.parametrize("editor_cls", EDITOR_CLASSES)
def test_undo_on_empty_history(editor_cls):
    ed = editor_cls("Initial")
    assert ed.can_undo() is False
    assert ed.undo() is False
    assert ed.text == "Initial"


@pytest.mark.parametrize("editor_cls", EDITOR_CLASSES)
def test_redo_on_empty_history(editor_cls):
    ed = editor_cls("Initial")
    assert ed.can_redo() is False
    assert ed.redo() is False
    assert ed.text == "Initial"


@pytest.mark.parametrize("editor_cls", EDITOR_CLASSES)
def test_empty_string_insertion(editor_cls):
    ed = editor_cls("Hello")
    assert ed.insert(2, "") == "Hello"
    assert ed.undo() is True
    assert ed.text == "Hello"
    assert ed.redo() is True
    assert ed.text == "Hello"


@pytest.mark.parametrize("editor_cls", EDITOR_CLASSES)
def test_boundary_insertion(editor_cls):
    ed = editor_cls("Core")
    assert ed.insert(0, "Start-") == "Start-Core"
    assert ed.insert(len(ed.text), "-End") == "Start-Core-End"
    assert ed.undo() is True
    assert ed.text == "Start-Core"
    assert ed.undo() is True
    assert ed.text == "Core"


@pytest.mark.parametrize("editor_cls", EDITOR_CLASSES)
def test_boundary_deletion(editor_cls):
    ed = editor_cls("Start-Core-End")
    assert ed.delete(0, 6) == "Core-End"
    assert ed.delete(4, 4) == "Core"
    assert ed.delete(0, 4) == ""
    assert ed.undo() is True
    assert ed.text == "Core"
    assert ed.undo() is True
    assert ed.text == "Core-End"
    assert ed.undo() is True
    assert ed.text == "Start-Core-End"


@pytest.mark.parametrize("editor_cls", EDITOR_CLASSES)
def test_invalid_positions_and_arguments(editor_cls):
    ed = editor_cls("Hello")
    with pytest.raises(ValueError):
        ed.insert(-1, "x")
    with pytest.raises(ValueError):
        ed.insert(6, "x")
    with pytest.raises(ValueError):
        ed.delete(-1, 1)
    with pytest.raises(ValueError):
        ed.delete(3, 3)  # 3 + 3 > 5
    with pytest.raises(ValueError):
        ed.delete(0, -2)
    with pytest.raises(ValueError):
        ed.replace(4, 2, "ab")
    with pytest.raises(ValueError):
        ed.insert(True, "x")  # bool must not be accepted as int position
    # Document and history must remain unchanged after failed operations
    assert ed.text == "Hello"
    assert ed.undo_count() == 0


@pytest.mark.parametrize("editor_cls", EDITOR_CLASSES)
def test_compound_rollback_on_invalid_subcommand(editor_cls):
    ed = editor_cls("Hello")
    with pytest.raises(ValueError):
        ed.apply_compound([
            ("insert", 5, " World"),
            ("delete", 100, 1),  # invalid
        ])
    assert ed.text == "Hello"
    assert ed.undo_count() == 0


@pytest.mark.parametrize("editor_cls", EDITOR_CLASSES)
def test_large_document_edits(editor_cls):
    base = "A" * 100_000
    ed = editor_cls(base)
    ed.insert(50_000, "MIDDLE")
    assert len(ed.text) == 100_006
    assert ed.text[50_000:50_006] == "MIDDLE"
    assert ed.undo() is True
    assert ed.text == base
    assert ed.redo() is True
    assert len(ed.text) == 100_006


@pytest.mark.parametrize("editor_cls", EDITOR_CLASSES)
def test_repeated_insertions_and_deletions(editor_cls):
    ed = editor_cls("")
    for i in range(50):
        ed.insert(len(ed.text), str(i % 10))
    assert len(ed.text) == 50
    for _ in range(50):
        ed.delete(len(ed.text) - 1, 1)
    assert ed.text == ""
    for _ in range(50):
        assert ed.undo() is True
    assert len(ed.text) == 50
    for _ in range(50):
        assert ed.undo() is True
    assert ed.text == ""
