"""Tests for Approach B: CommandEditor."""

from src.command_editor import CommandEditor


def test_basic_insertion():
    ed = CommandEditor("Hello")
    assert ed.insert(5, " World") == "Hello World"
    assert ed.undo_count() == 1
    assert ed.redo_count() == 0


def test_basic_deletion():
    ed = CommandEditor("Hello World")
    assert ed.delete(5, 6) == "Hello"
    assert ed.undo_count() == 1


def test_basic_replacement():
    ed = CommandEditor("Hello World")
    assert ed.replace(6, 5, "DSA") == "Hello DSA"
    assert ed.undo_count() == 1


def test_undo_one_and_multiple():
    ed = CommandEditor("Hello")
    ed.insert(5, " World")
    ed.insert(11, "!")
    assert ed.undo() is True
    assert ed.text == "Hello World"
    assert ed.undo() is True
    assert ed.text == "Hello"
    assert ed.undo_count() == 0
    assert ed.redo_count() == 2


def test_redo_one_and_multiple():
    ed = CommandEditor("Hello")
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
    ed = CommandEditor("Hello")
    ed.insert(5, " World")
    ed.insert(11, "!")
    ed.undo()
    ed.undo()
    ed.redo()
    assert ed.text == "Hello World"
    ed.insert(11, " Narayan")
    assert ed.text == "Hello World Narayan"
    assert ed.redo_count() == 0
    assert ed.redo() is False


def test_repeated_undo_redo_toggling():
    ed = CommandEditor("ABC")
    ed.replace(1, 1, "XYZ")
    for _ in range(10):
        assert ed.undo() is True
        assert ed.text == "ABC"
        assert ed.redo() is True
        assert ed.text == "AXYZC"


def test_compound_operations_reverse_order():
    ed = CommandEditor("abcdef")
    # Step 1: insert "12" at 2 -> "ab12cdef"
    # Step 2: delete 2 chars at 4 ("cd") -> "ab12ef"
    # Step 3: replace 2 chars at 0 ("ab") with "XYZW" -> "XYZW12ef"
    ed.apply_compound([
        ("insert", 2, "12"),
        ("delete", 4, 2),
        ("replace", 0, 2, "XYZW"),
    ])
    assert ed.text == "XYZW12ef"
    assert ed.undo_count() == 1
    assert ed.undo() is True
    assert ed.text == "abcdef"
    assert ed.redo() is True
    assert ed.text == "XYZW12ef"
