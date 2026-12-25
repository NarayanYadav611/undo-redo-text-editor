"""Generate the final academic submission PDF for DSA Case Study 27."""

from __future__ import annotations

import csv
import subprocess
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_PDF = PROJECT_ROOT / "submission" / "DSA_Case_Study_27_Undo_Redo_Text_Editor.pdf"
GITHUB_URL = "https://github.com/NarayanYadav611/undo-redo-text-editor"


def get_styles():
    base = getSampleStyleSheet()
    return {
        "CoverTitle": ParagraphStyle(
            "CoverTitle", parent=base["Title"], fontSize=26, leading=32,
            alignment=TA_CENTER, textColor=colors.HexColor("#1B365D"), spaceAfter=12,
        ),
        "CoverSub": ParagraphStyle(
            "CoverSub", parent=base["Normal"], fontSize=14, leading=20,
            alignment=TA_CENTER, textColor=colors.HexColor("#4A5568"), spaceAfter=8,
        ),
        "H1": ParagraphStyle(
            "H1", parent=base["Heading1"], fontSize=14.5, leading=19,
            textColor=colors.HexColor("#1B365D"), spaceBefore=12, spaceAfter=5,
        ),
        "H2": ParagraphStyle(
            "H2", parent=base["Heading2"], fontSize=11.5, leading=15,
            textColor=colors.HexColor("#0D9488"), spaceBefore=8, spaceAfter=4,
        ),
        "Body": ParagraphStyle(
            "Body", parent=base["Normal"], fontSize=10, leading=14.2,
            alignment=TA_LEFT, spaceAfter=6,
        ),
        "Bullet": ParagraphStyle(
            "Bullet", parent=base["Normal"], fontSize=10, leading=14,
            leftIndent=16, spaceAfter=3,
        ),
        "Code": ParagraphStyle(
            "Code", parent=base["Code"], fontName="Courier", fontSize=8.0, leading=10.5,
            backColor=colors.HexColor("#F8FAFC"), borderColor=colors.HexColor("#CBD5E1"),
            borderWidth=0.5, borderPadding=6, spaceBefore=4, spaceAfter=8,
        ),
        "TCell": ParagraphStyle("TCell", parent=base["Normal"], fontSize=8.8, leading=11.5),
        "THead": ParagraphStyle(
            "THead", parent=base["Normal"], fontSize=9, leading=11.5,
            textColor=colors.white, fontName="Helvetica-Bold",
        ),
    }


def make_table(rows, col_widths):
    t = Table(rows, colWidths=col_widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return t


def page_decor(canvas, doc):
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(0.65 * inch, 0.45 * inch, "DSA Case Study 27: Undo and Redo for a Text Editor | Narayan Yadav (MCA, Roll No. 15)")
    canvas.drawRightString(letter[0] - 0.65 * inch, 0.45 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf() -> None:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    st = get_styles()
    doc = SimpleDocTemplate(
        str(OUT_PDF), pagesize=letter,
        leftMargin=0.65 * inch, rightMargin=0.65 * inch,
        topMargin=0.65 * inch, bottomMargin=0.65 * inch,
        title="DSA Case Study 27: Undo and Redo for a Text Editor",
        author="Narayan Yadav",
    )

    # Load actual CSV highlights
    csv_rows = list(csv.DictReader(open(PROJECT_ROOT / "benchmarks" / "benchmark_results.csv", encoding="utf-8")))
    r_1mb_snap = next(r for r in csv_rows if r["suite"] == "size_scaling" and r["approach"] == "SnapshotEditor" and r["doc_label"] == "1MB")
    r_1mb_cmd = next(r for r in csv_rows if r["suite"] == "size_scaling" and r["approach"] == "CommandEditor" and r["doc_label"] == "1MB")

    # Capture real demo output
    demo_proc = subprocess.run([sys.executable, str(PROJECT_ROOT / "main.py")], capture_output=True, text=True, check=True)
    pytest_proc = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=str(PROJECT_ROOT), capture_output=True, text=True, check=True)
    pytest_summary = pytest_proc.stdout.strip().splitlines()[-1]

    story = []

    # 1. COVER PAGE
    story.append(Spacer(1, 1.3 * inch))
    story.append(Paragraph("DATA STRUCTURES AND ALGORITHMS", st["CoverSub"]))
    story.append(Paragraph("CASE STUDY NO. 27", st["CoverSub"]))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("Undo and Redo for a Text Editor", st["CoverTitle"]))
    story.append(Paragraph("Implementation, Verification, and Performance Analysis Using Stacks", st["CoverSub"]))
    story.append(Spacer(1, 0.7 * inch))

    cover_tbl = make_table(
        [
            [Paragraph("Field", st["THead"]), Paragraph("Details", st["THead"])],
            [Paragraph("<b>Project Title</b>", st["TCell"]), Paragraph("Undo and Redo for a Text Editor", st["TCell"])],
            [Paragraph("<b>Subject</b>", st["TCell"]), Paragraph("Data Structures and Algorithms", st["TCell"])],
            [Paragraph("<b>Student Name</b>", st["TCell"]), Paragraph("Narayan Yadav", st["TCell"])],
            [Paragraph("<b>Roll Number</b>", st["TCell"]), Paragraph("15", st["TCell"])],
            [Paragraph("<b>Class</b>", st["TCell"]), Paragraph("MCA", st["TCell"])],
            [Paragraph("<b>GitHub Repository</b>", st["TCell"]),
             Paragraph(f'<a href="{GITHUB_URL}" color="#2B6CB0"><u>{GITHUB_URL}</u></a>', st["TCell"])],
        ],
        [2.0 * inch, 4.9 * inch],
    )
    story.append(cover_tbl)
    story.append(PageBreak())

    # 2. ABSTRACT & 3. INTRODUCTION & 4. PROBLEM STATEMENT & 5. OBJECTIVES
    story.append(Paragraph("1. Abstract", st["H1"]))
    story.append(Paragraph(
        "This report presents the design, implementation, testing, and empirical evaluation of Undo and Redo functionality "
        "for a text editor using the Stack data structure. Two independent Python implementations are compared: a baseline "
        "Full Document Snapshot approach (<i>SnapshotEditor</i>) and a primary Reversible Command Stack approach (<i>CommandEditor</i>). "
        "Both implementations support text insertion, deletion, replacement, and atomic compound operations, and were verified "
        "against 40 automated pytest tests and a 5-seed independent oracle. Experimental benchmarks across 1 KB to 1 MB documents "
        "show that <i>CommandEditor</i> reduces peak memory by 82.9x on 1 MB files (3.05 MB vs. 252.87 MB), while <i>SnapshotEditor</i> "
        "achieves O(1) reference-swap undo/redo latency.",
        st["Body"],
    ))

    story.append(Paragraph("2. Introduction", st["H1"]))
    story.append(Paragraph(
        "Interactive text editors rely on Undo and Redo so users can safely recover from mistakes and experiment with edits. "
        "Because editing actions are reversed in reverse chronological order, managing edit history is a classic application of "
        "stacks in Data Structures and Algorithms.",
        st["Body"],
    ))

    story.append(Paragraph("3. Problem Statement", st["H1"]))
    story.append(Paragraph(
        "A text editor must support inserting, deleting, and replacing text, undoing and redoing multiple consecutive edits, "
        "grouping compound operations atomically, handling empty history safely, and clearing stale redo history whenever a new "
        "edit is performed after an undo.",
        st["Body"],
    ))

    story.append(Paragraph("4. Project Objectives", st["H1"]))
    for b in [
        "• Formalize text editor undo/redo as a two-stack state machine with explicit correctness invariants.",
        "• Implement both Snapshot-Based and Reversible Command-Based approaches cleanly in Python.",
        "• Validate correctness using automated unit tests, edge-case checks, and an independent oracle.",
        "• Measure and compare execution time, undo/redo latency, and peak memory usage.",
    ]:
        story.append(Paragraph(b, st["Bullet"]))

    # 6. STACK DATA STRUCTURE & 7. LIFO PRINCIPLE
    story.append(Paragraph("5. Stack Data Structure &amp; LIFO Principle", st["H1"]))
    story.append(Paragraph(
        "A <b>Stack</b> is a linear abstract data type supporting two primary operations: <b>Push</b> (insert at the top) and "
        "<b>Pop</b> (remove from the top). It follows the <b>LIFO (Last-In, First-Out)</b> principle, meaning the most recently "
        "added element is always the first one removed. In Python, a standard <i>list</i> provides O(1) amortized <i>append()</i> "
        "and O(1) <i>pop()</i>. Using two stacks—<b>undo_stack</b> and <b>redo_stack</b>—models timeline navigation directly.",
        st["Body"],
    ))

    # 8. SYSTEM ARCHITECTURE & 9. FOLDER STRUCTURE
    story.append(Paragraph("6. System Architecture &amp; Folder Structure", st["H1"]))
    story.append(Paragraph(
        "Both editors expose an identical public interface (<i>insert</i>, <i>delete</i>, <i>replace</i>, <i>apply_compound</i>, "
        "<i>undo</i>, <i>redo</i>, <i>text</i>) so they can be tested and benchmarked fairly on identical workloads.",
        st["Body"],
    ))
    story.append(Preformatted(
"""undo-redo-text-editor/
├── main.py                              # Terminal demonstration
├── requirements.txt                     # Dependencies
├── .gitignore
├── src/
│   ├── commands.py                      # Command, Insert, Delete, Replace, CompoundCommand
│   ├── snapshot_editor.py               # Approach A: SnapshotEditor
│   └── command_editor.py                # Approach B: CommandEditor
├── tests/                               # 40 pytest unit, edge-case & oracle tests
├── benchmarks/                          # Benchmark suite, CSV & report generators
├── graphs/                              # 4 PNG performance graphs
├── docs/                                # Pseudocode.md & academic PDFs
├── presentation/                        # 4-slide PowerPoint presentation
├── screenshots/                         # Actual terminal output screenshots
└── submission/                          # Final submission PDF""",
        st["Code"],
    ))

    # 10. SNAPSHOT APPROACH & 11. COMMAND APPROACH
    story.append(Paragraph("7. Snapshot-Based Approach (Approach A – Baseline)", st["H1"]))
    story.append(Paragraph(
        "Before every edit, <i>SnapshotEditor</i> pushes a complete copy of the current document string onto <i>_undo_stack</i> "
        "and clears <i>_redo_stack</i>. Undo pops the latest snapshot and pushes the current document onto <i>_redo_stack</i>. "
        "While simple and O(1) for undo/redo pointer swaps, storing full documents consumes O(m * n) memory.",
        st["Body"],
    ))

    story.append(Paragraph("8. Command-Based Approach (Approach B – Primary)", st["H1"]))
    story.append(Paragraph(
        "<i>CommandEditor</i> stores lightweight command objects containing only the minimal data required for reversal: "
        "<i>InsertCommand(position, text)</i>, <i>DeleteCommand(position, length, deleted_text)</i>, and "
        "<i>ReplaceCommand(position, length, original_text, new_text)</i>. History space scales as O(m * k), where k is the "
        "edited slice length (k &lt;&lt; n).",
        st["Body"],
    ))

    # 12. ALGORITHMS & 13. COMPLETE PSEUDOCODE & 14. COMPOUND OPERATIONS
    story.append(Paragraph("9. Algorithms, Pseudocode &amp; Compound Operations", st["H1"]))
    pseudocode_text = (PROJECT_ROOT / "docs" / "Pseudocode.md").read_text(encoding="utf-8")
    # Render clean pseudocode blocks
    story.append(Preformatted(pseudocode_text.replace("# Pseudocode – DSA Case Study 27: Undo and Redo for a Text Editor\n\n", ""), st["Code"]))
    story.append(Paragraph(
        "<b>Compound Operations:</b> <i>CompoundCommand</i> executes a list of sub-commands in order. If any sub-command raises "
        "a <i>ValueError</i>, already-executed sub-commands are rolled back in reverse order so the document stays consistent. "
        "A single <i>undo()</i> reverses all sub-commands in reverse order; a single <i>redo()</i> reapplies them in original order.",
        st["Body"],
    ))

    # 15. TIME & SPACE COMPLEXITY & 16. COMPARISON
    story.append(Paragraph("10. Time &amp; Space Complexity and Empirical Comparison", st["H1"]))
    story.append(Paragraph(
        "Because Python strings are immutable, string slicing during edits (and during command undo/redo reconstruction) takes "
        "O(n) time. Measured results on 1 MB documents (500 operations, 5 repeats) confirm:",
        st["Body"],
    ))
    story.append(make_table(
        [
            [Paragraph("Metric / Complexity", st["THead"]), Paragraph("SnapshotEditor (Baseline)", st["THead"]), Paragraph("CommandEditor (Primary)", st["THead"])],
            [Paragraph("Edit Time (Insert/Del/Rep)", st["TCell"]), Paragraph("O(n) slice + O(1) push", st["TCell"]), Paragraph("O(n) slice + O(1) push", st["TCell"])],
            [Paragraph("Undo / Redo Time", st["TCell"]), Paragraph("O(1) reference swap (~0.35 us)", st["TCell"]), Paragraph("O(n) str rebuild (91.1 / 110.0 us at 1 MB)", st["TCell"])],
            [Paragraph("History Space (m edits)", st["TCell"]), Paragraph("O(m * n)", st["TCell"]), Paragraph("O(m * k), k &lt;&lt; n", st["TCell"])],
            [Paragraph("Measured Peak Memory (1 MB, 500 ops)", st["TCell"]), Paragraph(f"{float(r_1mb_snap['peak_memory_mb_mean']):.2f} MB", st["TCell"]), Paragraph(f"<b>{float(r_1mb_cmd['peak_memory_mb_mean']):.2f} MB (82.9x less)</b>", st["TCell"])],
            [Paragraph("Measured History Storage (1 MB)", st["TCell"]), Paragraph(f"{float(r_1mb_snap['history_kb_mean']):,.2f} KB", st["TCell"]), Paragraph(f"<b>{float(r_1mb_cmd['history_kb_mean']):.2f} KB</b>", st["TCell"])],
        ],
        [2.3 * inch, 2.2 * inch, 2.4 * inch],
    ))
    story.append(Spacer(1, 0.12 * inch))

    # 17. ACTUAL IMPLEMENTATION DETAILS
    story.append(Paragraph("11. Actual Implementation Details", st["H1"]))
    story.append(Paragraph(
        "Key implementation highlights from <i>src/commands.py</i> and <i>src/command_editor.py</i> include strict bounds validation "
        "(rejecting booleans and out-of-range indices with <i>ValueError</i>) and atomic compound rollback:",
        st["Body"],
    ))
    cmd_excerpt = "\n".join((PROJECT_ROOT / "src" / "command_editor.py").read_text(encoding="utf-8").splitlines()[:48])
    story.append(Preformatted(cmd_excerpt, st["Code"]))

    # 18. TESTING METHODOLOGY & 19. VERIFIED TEST RESULTS
    story.append(Paragraph("12. Testing Methodology &amp; Verified Test Results", st["H1"]))
    story.append(Paragraph(
        f"Automated testing was performed using <b>pytest</b> across unit tests, boundary/invalid-input tests, and an independent "
        f"timeline oracle (<i>ReferenceOracle</i>) running 5 deterministic random seeds of 250 mixed operations each. "
        f"Actual execution result: <b>{pytest_summary}</b> (0 failures).",
        st["Body"],
    ))

    # 20. SAMPLE EXECUTION OUTPUT
    story.append(Paragraph("13. Sample Execution Output (main.py)", st["H1"]))
    demo_lines = demo_proc.stdout.strip().splitlines()
    # Show Approach B + Verification excerpt for clean readability
    excerpt_start = next((i for i, l in enumerate(demo_lines) if "Approach B" in l), 0)
    story.append(Preformatted("\n".join(demo_lines[excerpt_start:]), st["Code"]))

    # 21. ACTUAL SCREENSHOTS
    story.append(PageBreak())
    story.append(Paragraph("14. Actual Program &amp; Test Execution Screenshots", st["H1"]))
    story.append(Paragraph("Figure 1: Actual terminal execution of <i>python3 main.py</i> showing both editors and final verification.", st["Body"]))
    story.append(Image(str(PROJECT_ROOT / "screenshots" / "01_main_demo_output.png"), width=3.75 * inch, height=8.44 * inch))
    story.append(PageBreak())

    story.append(Paragraph("Figure 2: Actual <i>python3 -m pytest -v</i> execution showing all 40 automated tests passing.", st["Body"]))
    story.append(Image(str(PROJECT_ROOT / "screenshots" / "02_pytest_results.png"), width=5.9 * inch, height=6.99 * inch))
    story.append(Spacer(1, 0.2 * inch))

    # 22. GITHUB REPOSITORY LINK & 23. CONCLUSION
    story.append(Paragraph("15. GitHub Repository", st["H1"]))
    story.append(Paragraph(
        f'The complete source code, tests, benchmarks, and documentation are hosted at: '
        f'<a href="{GITHUB_URL}" color="#2B6CB0"><u>{GITHUB_URL}</u></a>',
        st["Body"],
    ))

    story.append(Paragraph("16. Conclusion", st["H1"]))
    story.append(Paragraph(
        "This case study demonstrates how two LIFO stacks cleanly solve undo and redo history management while enforcing "
        "redo-branch invalidation on new edits. While full-document snapshots offer O(1) reference-swap undo, the Reversible "
        "Command Stack architecture (<i>CommandEditor</i>) is strongly preferred for practical text editors because it reduces "
        "memory consumption by orders of magnitude while preserving 100% functional equivalence.",
        st["Body"],
    ))

    doc.build(story, onFirstPage=page_decor, onLaterPages=page_decor)
    print(f"Generated {OUT_PDF}")


if __name__ == "__main__":
    build_pdf()
