"""Demonstration script for DSA Case Study 27: Undo and Redo for a Text Editor."""

from src.command_editor import CommandEditor
from src.snapshot_editor import SnapshotEditor


def run_demo(editor_name: str, editor) -> None:
    """Run a step-by-step demonstration on a given editor instance."""
    print("=" * 64)
    print(f"DEMONSTRATION: {editor_name}")
    print("=" * 64)

    def show(step_label: str) -> None:
        print(
            f"[{step_label}]\n"
            f"  Document   : {editor.text!r}\n"
            f"  Undo stack : {editor.undo_count()} | Redo stack: {editor.redo_count()}"
        )

    show("1. Initial text")

    editor.insert(5, " World")
    show('2. Insert " World" at pos 5')

    editor.insert(11, "!")
    show('   Insert "!" at pos 11')

    editor.delete(5, 6)
    show("3. Delete 6 chars at pos 5")

    editor.undo()
    show("   Undo delete")

    editor.replace(6, 5, "Python")
    show('4. Replace "World" with "Python" at pos 6')

    editor.undo()
    show("5. Undo replace")

    editor.undo()
    show("   Undo insert '!'")

    editor.redo()
    show("6. Redo insert '!'")

    editor.undo()
    show("   Undo insert '!' again before branching")

    editor.insert(len(editor.text), " Narayan")
    show('7 & 8. New edit after undo: Insert " Narayan" (clears redo)')

    editor.apply_compound(
        [
            ("insert", 0, ">>> "),
            ("replace", 4, 5, "Hi"),
            ("insert", len(">>> Hi World Narayan"), " [Done]"),
        ]
    )
    show("9. Compound action (prefix + replace + suffix)")

    editor.undo()
    show("   Single Undo of compound action")

    editor.redo()
    show("   Single Redo of compound action")
    print()


def main() -> None:
    snapshot_ed = SnapshotEditor("Hello")
    command_ed = CommandEditor("Hello")

    run_demo("Approach A - SnapshotEditor (Baseline)", snapshot_ed)
    run_demo("Approach B - CommandEditor (Primary)", command_ed)

    assert snapshot_ed.text == command_ed.text, "Mismatch between editors!"
    print("Verification: Both editors produced identical final document state.")


if __name__ == "__main__":
    main()
