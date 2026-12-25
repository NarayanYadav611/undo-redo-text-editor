"""Tests for Approach A: SnapshotEditor."""

import pytest

from src.snapshot_editor import SnapshotEditor


def test_basic_insertion():
    ed = SnapshotEditor("Hello")
    assert ed.insert(5, " World") == "Hello World"
    assert ed.undo_count() == 1
    assert ed.redo_count() == 0


def test_basic_deletion():
    ed = SnapshotEditor("Hello World")
    assert ed.delete(5, 6) == "Hello"
    assert ed.undo_count() == 1


def test_basic_replacement():
    ed = SnapshotEditor("Hello World")
    assert ed.replace(6, 5, "DSA") == "Hello DSA"
    assert ed.undo_count() == 1


def test_undo_one_and_multiple():
    ed = SnapshotEditor("Hello")
    ed.insert(5, " World")
    ed.insert(11, "!")
    assert ed.undo() is True
    assert ed.text == "Hello World"
    assert ed.undo() is True
    assert ed.text == "Hello"
    assert ed.undo_count() == 0
    assert ed.redo_count() == 2


def test_redo_one_and_multiple():
    ed = SnapshotEditor("Hello")
    ed.insert(5, " World")
    ed.insert(11, "!")
    ed.undo()
    ed.undo()
    assert ed.redo() is True
    assert ed.text == "Hello World"
    assert ed.redo() is True
    assert ed.text == "Hello World!"
    assert ed.redo_count() == 0
    assert ed.undo_count() == 2


def test_new_edit_clears_redo_history():
    ed = SnapshotEditor("Hello")
    ed.insert(5, " World")
    ed.insert(11, "!")
    ed.undo()
    assert ed.text == "Hello World"
    ed.undo()
    assert ed.text == "Hello"
    ed.redo()
    assert ed.text == "Hello World"
    ed.insert(5, " Narayan")
    # Inserting at pos 5 puts " Narayan" before " World"
    assert ed.text == "Hello Narayan World"
    assert ed.redo_count() == 0
    assert ed.redo() is False


def test_prompt_example_sequence():
    ed = SnapshotEditor("Hello")
    ed.insert(5, " World")
    assert ed.text == "Hello World"
    ed.insert(11, "!")
    assert ed.text == "Hello World!"
    assert ed.undo() is True
    assert ed.text == "Hello World"
    assert ed.undo() is True
    assert ed.text == "Hello"
    assert ed.redo() is True
    assert ed.text == "Hello World"
    ed.delete(5, 6)  # back to "Hello"
    ed.insert(5, " Narayan")
    assert ed.text == "Hello Narayan"
    assert ed.can_redo() is False


def test_repeated_undo_redo_toggling():
    ed = SnapshotEditor("ABC")
    ed.replace(1, 1, "XYZ")
    for _ in range(10):
        assert ed.undo() is True
        assert ed.text == "ABC"
        assert ed.redo() is True
        assert ed.text == "AXYZC"


def test_compound_operations():
    ed = SnapshotEditor("Hello")
    ed.apply_compound([
        ("insert", 5, " World"),
        ("replace", 0, 5, "Hi"),
        ("insert", 8, "!"),
    ])
    assert ed.text == "Hi World!"
    assert ed.undo_count() == 1
    assert ed.undo() is True
    assert ed.text == "Hello"
    assert ed.redo() is True
    assert ed.text == "Hi World!"
