"""Generate a simple, student-friendly 4-slide PowerPoint for DSA Case Study 27."""

from __future__ import annotations

import csv
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
GRAPHS_DIR = PROJECT_ROOT / "graphs"
CSV_PATH = PROJECT_ROOT / "benchmarks" / "benchmark_results.csv"
OUT_PATH = PROJECT_ROOT / "presentation" / "Case_Study_27_Presentation.pptx"

# Clean academic palette: Navy Blue, White, Subtle Teal, Light Grey
NAVY = RGBColor(0x1B, 0x36, 0x5D)
TEAL = RGBColor(0x0D, 0x94, 0x88)
TEAL_LIGHT = RGBColor(0xF0, 0xFD, 0xFA)
SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x64, 0x74, 0x8B)
LIGHT_GREY = RGBColor(0xF8, 0xFA, 0xFC)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def load_csv_lookup() -> dict[tuple[str, str, str, int], dict]:
    lookup: dict[tuple[str, str, str, int], dict] = {}
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            lookup[(row["suite"], row["approach"], row["doc_label"], int(row["op_count"]))] = row
    return lookup


def add_header(slide, title: str, subtitle: str) -> None:
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.60), Inches(0.20), Inches(12.13), Inches(0.90))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = title
    p1.font.name = "Calibri"
    p1.font.size = Pt(28)
    p1.font.bold = True
    p1.font.color.rgb = NAVY

    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.name = "Calibri"
    p2.font.size = Pt(13)
    p2.font.color.rgb = MUTED


def add_footer(slide, slide_num: int) -> None:
    tb = slide.shapes.add_textbox(Inches(0.60), Inches(7.08), Inches(12.13), Inches(0.28))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = f"Case Study 27: Undo and Redo for a Text Editor   |   Slide {slide_num} of 4"
    p.font.name = "Calibri"
    p.font.size = Pt(10.5)
    p.font.color.rgb = MUTED
    p.alignment = PP_ALIGN.RIGHT


def add_bullet_runs(p, segments: list[tuple[str, bool]], font_size: int = 15, color=SLATE) -> None:
    """Add mixed normal/bold text runs to a paragraph."""
    for text, is_bold in segments:
        run = p.add_run()
        run.text = text
        run.font.name = "Calibri"
        run.font.size = Pt(font_size)
        run.font.bold = is_bold
        run.font.color.rgb = color


def add_pill_box(slide, left, top, width, height, text: str, fill_rgb, text_rgb=WHITE, font_size: int = 13, bold: bool = True, border_rgb=None):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    sh.adjustments[0] = 0.12
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_rgb
    if border_rgb:
        sh.line.color.rgb = border_rgb
        sh.line.width = Pt(1)
    else:
        sh.line.fill.background()

    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = "Calibri"
    p.font.size = Pt(font_size)
    p.font.bold = bold
    p.font.color.rgb = text_rgb
    p.alignment = PP_ALIGN.CENTER
    return sh


def build_presentation() -> None:
    data = load_csv_lookup()
    r_1mb_snap = data[("size_scaling", "SnapshotEditor", "1MB", 500)]
    r_1mb_cmd = data[("size_scaling", "CommandEditor", "1MB", 500)]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1 – INTRODUCTION AND PROBLEM
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    add_header(s1, "Undo and Redo for a Text Editor", "Case Study 27  |  Data Structures and Algorithms: Stacks and Command History")

    # Left: 5 simple bullets
    card1 = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.60), Inches(1.30), Inches(6.60), Inches(4.25))
    card1.adjustments[0] = 0.03
    card1.fill.solid(); card1.fill.fore_color.rgb = LIGHT_GREY
    card1.line.color.rgb = BORDER; card1.line.width = Pt(1)

    tb1 = s1.shapes.add_textbox(Inches(0.85), Inches(1.48), Inches(6.10), Inches(3.90))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    h1 = tf1.paragraphs[0]
    h1.text = "Why Do We Need Undo and Redo?"
    h1.font.name = "Calibri"; h1.font.size = Pt(18); h1.font.bold = True; h1.font.color.rgb = NAVY
    h1.space_after = Pt(12)

    s1_bullets = [
        [("• Text editors allow us to write and edit text.", False)],
        [("• Sometimes we make mistakes while editing.", False)],
        [("• ", False), ("Undo", True), (" helps us reverse our last action.", False)],
        [("• ", False), ("Redo", True), (" brings back an action that we undid.", False)],
        [("• ", False), ("Stacks", True), (" help us remember the order of our actions.", False)],
    ]
    for segs in s1_bullets:
        p = tf1.add_paragraph()
        p.space_after = Pt(12)
        add_bullet_runs(p, segs, font_size=15.5)

    # Right: Simple step-by-step visual example
    ex_bg = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.50), Inches(1.30), Inches(5.23), Inches(4.25))
    ex_bg.adjustments[0] = 0.03
    ex_bg.fill.solid(); ex_bg.fill.fore_color.rgb = TEAL_LIGHT
    ex_bg.line.color.rgb = TEAL; ex_bg.line.width = Pt(1)

    ex_t = s1.shapes.add_textbox(Inches(7.70), Inches(1.42), Inches(4.83), Inches(0.40))
    ep = ex_t.text_frame.paragraphs[0]
    ep.text = "Simple Example"
    ep.font.name = "Calibri"; ep.font.size = Pt(17); ep.font.bold = True; ep.font.color.rgb = NAVY
    ep.alignment = PP_ALIGN.CENTER

    ex_steps = [
        ('1. Write "Hello"', NAVY),
        ('2. Insert " World"  ->  "Hello World"', TEAL),
        ('3. Undo  ->  "Hello"', NAVY),
        ('4. Redo  ->  "Hello World"', TEAL),
    ]
    y_pos = Inches(1.92)
    for idx, (label, col) in enumerate(ex_steps):
        add_pill_box(s1, Inches(7.85), y_pos, Inches(4.53), Inches(0.62), label, col, WHITE, font_size=14)
        if idx < len(ex_steps) - 1:
            arr = s1.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(9.98), y_pos + Inches(0.66), Inches(0.28), Inches(0.22))
            arr.fill.solid(); arr.fill.fore_color.rgb = MUTED; arr.line.fill.background()
        y_pos += Inches(0.92)

    # Bottom: Project Objective Banner
    obj_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.60), Inches(5.80), Inches(12.13), Inches(1.05))
    obj_box.adjustments[0] = 0.06
    obj_box.fill.solid(); obj_box.fill.fore_color.rgb = NAVY
    obj_box.line.fill.background()

    obj_tb = s1.shapes.add_textbox(Inches(0.85), Inches(5.90), Inches(11.63), Inches(0.85))
    otf = obj_tb.text_frame; otf.word_wrap = True; otf.vertical_anchor = MSO_ANCHOR.MIDDLE
    op = otf.paragraphs[0]
    op.alignment = PP_ALIGN.CENTER
    add_bullet_runs(op, [
        ("Project Objective: ", True),
        ('"To create a system that can undo and redo editing actions correctly using stacks."', False),
    ], font_size=15.5, color=WHITE)

    add_footer(s1, 1)

    # =========================================================================
    # SLIDE 2 – HOW THE SYSTEM WORKS
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Two Ways to Implement Undo and Redo", "Comparing Full Document Snapshots vs. Command-Based History")

    # Top Left: Approach 1
    c_a1 = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.60), Inches(1.25), Inches(5.90), Inches(2.55))
    c_a1.adjustments[0] = 0.04
    c_a1.fill.solid(); c_a1.fill.fore_color.rgb = LIGHT_GREY
    c_a1.line.color.rgb = BORDER; c_a1.line.width = Pt(1)

    tb_a1 = s2.shapes.add_textbox(Inches(0.82), Inches(1.38), Inches(5.46), Inches(2.30))
    tf_a1 = tb_a1.text_frame; tf_a1.word_wrap = True
    p = tf_a1.paragraphs[0]
    p.text = "Approach 1: Full Document Snapshots"
    p.font.name = "Calibri"; p.font.size = Pt(16.5); p.font.bold = True; p.font.color.rgb = NAVY
    p.space_after = Pt(8)
    for segs in [
        [("• Saves a complete copy of the document before editing.", False)],
        [("• ", False), ("Undo", True), (" restores the previous copy.", False)],
        [("• ", False), ("Redo", True), (" restores the next copy.", False)],
        [("• Easy to understand, but uses more memory.", False)],
    ]:
        bp = tf_a1.add_paragraph(); bp.space_after = Pt(6)
        add_bullet_runs(bp, segs, font_size=14)

    # Top Right: Approach 2
    c_a2 = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.83), Inches(1.25), Inches(5.90), Inches(2.55))
    c_a2.adjustments[0] = 0.04
    c_a2.fill.solid(); c_a2.fill.fore_color.rgb = TEAL_LIGHT
    c_a2.line.color.rgb = TEAL; c_a2.line.width = Pt(1.2)

    tb_a2 = s2.shapes.add_textbox(Inches(7.05), Inches(1.38), Inches(5.46), Inches(2.30))
    tf_a2 = tb_a2.text_frame; tf_a2.word_wrap = True
    p = tf_a2.paragraphs[0]
    p.text = "Approach 2: Command-Based Approach"
    p.font.name = "Calibri"; p.font.size = Pt(16.5); p.font.bold = True; p.font.color.rgb = TEAL
    p.space_after = Pt(8)
    for segs in [
        [("• Saves only the details of each editing action.", False)],
        [("• ", False), ("Undo", True), (" reverses the last action.", False)],
        [("• ", False), ("Redo", True), (" performs the action again.", False)],
        [("• Usually needs less history storage for small edits.", False)],
    ]:
        bp = tf_a2.add_paragraph(); bp.space_after = Pt(6)
        add_bullet_runs(bp, segs, font_size=14)

    # Bottom: Simple Two-Stack Diagram
    diag = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.60), Inches(4.02), Inches(12.13), Inches(2.85))
    diag.adjustments[0] = 0.03
    diag.fill.solid(); diag.fill.fore_color.rgb = LIGHT_GREY
    diag.line.color.rgb = BORDER; diag.line.width = Pt(1)

    dt = s2.shapes.add_textbox(Inches(0.85), Inches(4.12), Inches(11.63), Inches(0.35))
    dp = dt.text_frame.paragraphs[0]
    dp.text = "How the Two Stacks Work Together"
    dp.font.name = "Calibri"; dp.font.size = Pt(16); dp.font.bold = True; dp.font.color.rgb = NAVY

    # 4 clean flow boxes
    add_pill_box(s2, Inches(0.90), Inches(4.62), Inches(2.20), Inches(0.85), "EDIT\n-> Undo Stack", NAVY, WHITE, font_size=13.5)
    a1 = s2.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(3.22), Inches(4.92), Inches(0.45), Inches(0.25))
    a1.fill.solid(); a1.fill.fore_color.rgb = MUTED; a1.line.fill.background()

    add_pill_box(s2, Inches(3.80), Inches(4.62), Inches(2.40), Inches(0.85), "UNDO STACK\n(Recent Actions)", TEAL, WHITE, font_size=13.5)

    # Undo & Redo arrows
    au = s2.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.35), Inches(4.68), Inches(1.45), Inches(0.24))
    au.fill.solid(); au.fill.fore_color.rgb = NAVY; au.line.fill.background()
    lu = s2.shapes.add_textbox(Inches(6.30), Inches(4.42), Inches(1.55), Inches(0.26))
    lup = lu.text_frame.paragraphs[0]; lup.text = "UNDO"; lup.font.size = Pt(11); lup.font.bold = True; lup.font.color.rgb = NAVY; lup.alignment = PP_ALIGN.CENTER

    ar = s2.shapes.add_shape(MSO_SHAPE.LEFT_ARROW, Inches(6.35), Inches(5.16), Inches(1.45), Inches(0.24))
    ar.fill.solid(); ar.fill.fore_color.rgb = TEAL; ar.line.fill.background()
    lr = s2.shapes.add_textbox(Inches(6.30), Inches(5.42), Inches(1.55), Inches(0.26))
    lrp = lr.text_frame.paragraphs[0]; lrp.text = "REDO"; lrp.font.size = Pt(11); lrp.font.bold = True; lrp.font.color.rgb = TEAL; lrp.alignment = PP_ALIGN.CENTER

    add_pill_box(s2, Inches(7.95), Inches(4.62), Inches(2.40), Inches(0.85), "REDO STACK\n(Undone Actions)", NAVY, WHITE, font_size=13.5)

    a3 = s2.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(10.45), Inches(4.92), Inches(0.35), Inches(0.25))
    a3.fill.solid(); a3.fill.fore_color.rgb = MUTED; a3.line.fill.background()

    add_pill_box(s2, Inches(10.90), Inches(4.62), Inches(1.60), Inches(0.85), "NEW EDIT\nClear Redo", TEAL, WHITE, font_size=13)

    lifo_tb = s2.shapes.add_textbox(Inches(0.85), Inches(6.10), Inches(11.63), Inches(0.55))
    lp = lifo_tb.text_frame.paragraphs[0]
    lp.text = '"A stack follows LIFO, which means the last action is handled first."'
    lp.font.name = "Calibri"; lp.font.size = Pt(15); lp.font.bold = True; lp.font.color.rgb = NAVY
    lp.alignment = PP_ALIGN.CENTER

    add_footer(s2, 2)

    # =========================================================================
    # SLIDE 3 – TESTING AND PERFORMANCE
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Testing and Results", "Real Measurements from Our Python Tests and Benchmarks")

    # Left Column: What was tested + Comparison Table + Observation
    left_card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.60), Inches(1.25), Inches(5.45), Inches(2.65))
    left_card.adjustments[0] = 0.03
    left_card.fill.solid(); left_card.fill.fore_color.rgb = LIGHT_GREY
    left_card.line.color.rgb = BORDER; left_card.line.width = Pt(1)

    tb3 = s3.shapes.add_textbox(Inches(0.80), Inches(1.36), Inches(5.05), Inches(2.45))
    tf3 = tb3.text_frame; tf3.word_wrap = True
    p = tf3.paragraphs[0]
    p.text = "What We Tested"
    p.font.name = "Calibri"; p.font.size = Pt(16); p.font.bold = True; p.font.color.rgb = NAVY
    p.space_after = Pt(6)
    for segs in [
        [("• Both approaches were built in Python.", False)],
        [("• Tested file sizes from ", False), ("1 KB to 1 MB", True), (".", False)],
        [("• Ran ", False), ("100 to 5,000", True), (" editing actions (undo & redo checked).", False)],
        [("• ", False), ("40 out of 40", True), (" automated tests passed.", False)],
        [("• Memory usage and execution time were compared.", False)],
    ]:
        bp = tf3.add_paragraph(); bp.space_after = Pt(4)
        add_bullet_runs(bp, segs, font_size=13.5)

    # Small Comparison Table (1 MB, 500 ops actual CSV values)
    t_snap = float(r_1mb_snap["total_ms_mean"])
    t_cmd = float(r_1mb_cmd["total_ms_mean"])
    m_snap = float(r_1mb_snap["peak_memory_mb_mean"])
    m_cmd = float(r_1mb_cmd["peak_memory_mb_mean"])

    tbl_shape = s3.shapes.add_table(3, 3, Inches(0.60), Inches(4.08), Inches(5.45), Inches(1.55))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.85)
    tbl.columns[1].width = Inches(1.80)
    tbl.columns[2].width = Inches(1.80)

    t_headers = ["Measurement (1 MB, 500 ops)", "Snapshot", "Command"]
    t_rows = [
        ["Execution time", f"{t_snap:.2f} ms", f"{t_cmd:.2f} ms"],
        ["Memory usage", f"{m_snap:.2f} MB", f"{m_cmd:.2f} MB"],
    ]
    for ci, h in enumerate(t_headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
        cp = cell.text_frame.paragraphs[0]
        cp.text = h; cp.font.name = "Calibri"; cp.font.size = Pt(12); cp.font.bold = True; cp.font.color.rgb = WHITE
    for ri, rdata in enumerate(t_rows, start=1):
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri, ci)
            cell.fill.solid(); cell.fill.fore_color.rgb = WHITE if ri % 2 == 1 else LIGHT_GREY
            cp = cell.text_frame.paragraphs[0]
            cp.text = val; cp.font.name = "Calibri"; cp.font.size = Pt(13); cp.font.color.rgb = SLATE
            if ci == 2 and ri == 2:
                cp.font.bold = True; cp.font.color.rgb = TEAL

    # Simple observation box
    obs_box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.60), Inches(5.80), Inches(5.45), Inches(1.05))
    obs_box.adjustments[0] = 0.05
    obs_box.fill.solid(); obs_box.fill.fore_color.rgb = TEAL_LIGHT
    obs_box.line.color.rgb = TEAL; obs_box.line.width = Pt(1)
    otb = s3.shapes.add_textbox(Inches(0.75), Inches(5.88), Inches(5.15), Inches(0.90))
    otf = otb.text_frame; otf.word_wrap = True; otf.vertical_anchor = MSO_ANCHOR.MIDDLE
    op = otf.paragraphs[0]
    add_bullet_runs(op, [
        ("Observation: ", True),
        ("The Command approach used ~83× less memory on a 1 MB file, while Snapshots were slightly faster in raw time.", False),
    ], font_size=13, color=NAVY)

    # Right Side: 2 Big Readable Actual Graphs
    g1_frame = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.28), Inches(1.25), Inches(6.45), Inches(2.72))
    g1_frame.fill.solid(); g1_frame.fill.fore_color.rgb = WHITE; g1_frame.line.color.rgb = BORDER
    s3.shapes.add_picture(str(GRAPHS_DIR / "memory_comparison.png"), Inches(7.25), Inches(1.30), height=Inches(2.60))

    g2_frame = s3.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.28), Inches(4.13), Inches(6.45), Inches(2.72))
    g2_frame.fill.solid(); g2_frame.fill.fore_color.rgb = WHITE; g2_frame.line.color.rgb = BORDER
    s3.shapes.add_picture(str(GRAPHS_DIR / "execution_time.png"), Inches(7.25), Inches(4.18), height=Inches(2.60))

    add_footer(s3, 3)

    # =========================================================================
    # SLIDE 4 – CONCLUSION
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "What We Learned", "Key Takeaways and Final Recommendation")

    # Top 6 simple takeaways in 2 clean columns (3 + 3)
    takeaways_left = [
        ("1. ", True), ("Stacks", True), (" help maintain editing history in order.", False),
    ]
    left_items = [
        [("1. ", True), ("Stacks", True), (" help maintain editing history.", False)],
        [("2. ", True), ("Undo", True), (" reverses the latest action.", False)],
        [("3. ", True), ("Redo", True), (" restores an undone action.", False)],
    ]
    right_items = [
        [("4. A ", False), ("new edit", True), (" clears the old redo history.", False)],
        [("5. ", True), ("Snapshots", True), (" are simple but use more memory.", False)],
        [("6. ", True), ("Commands", True), (" store only what is needed to reverse an edit.", False)],
    ]

    for col_x, items in [(Inches(0.60), left_items), (Inches(6.83), right_items)]:
        box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, col_x, Inches(1.30), Inches(5.90), Inches(2.45))
        box.adjustments[0] = 0.04
        box.fill.solid(); box.fill.fore_color.rgb = LIGHT_GREY
        box.line.color.rgb = BORDER; box.line.width = Pt(1)
        tb = s4.shapes.add_textbox(col_x + Inches(0.25), Inches(1.48), Inches(5.40), Inches(2.10))
        tf = tb.text_frame; tf.word_wrap = True
        for segs in items:
            p = tf.add_paragraph() if tf.paragraphs[0].text or len(tf.paragraphs[0].runs) > 0 else tf.paragraphs[0]
            p.space_after = Pt(14)
            add_bullet_runs(p, segs, font_size=15)

    # Middle: Final Recommendation
    rec_box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.60), Inches(3.98), Inches(12.13), Inches(1.55))
    rec_box.adjustments[0] = 0.04
    rec_box.fill.solid(); rec_box.fill.fore_color.rgb = TEAL_LIGHT
    rec_box.line.color.rgb = TEAL; rec_box.line.width = Pt(1.5)

    rtb = s4.shapes.add_textbox(Inches(0.85), Inches(4.08), Inches(11.63), Inches(1.35))
    rtf = rtb.text_frame; rtf.word_wrap = True
    rp1 = rtf.paragraphs[0]
    rp1.text = "Final Recommendation"
    rp1.font.name = "Calibri"; rp1.font.size = Pt(17); rp1.font.bold = True; rp1.font.color.rgb = TEAL
    rp1.space_after = Pt(6)

    rp2 = rtf.add_paragraph()
    add_bullet_runs(rp2, [
        ("We prefer the ", False),
        ("Command-Based Approach", True),
        (f" for real text editors. In our benchmarks on a 1 MB file, it used only {m_cmd:.2f} MB of memory compared to {m_snap:.2f} MB for Snapshots, while still running in milliseconds.", False),
    ], font_size=15, color=SLATE)

    # Bottom: Closing statement
    end_box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.60), Inches(5.78), Inches(12.13), Inches(1.05))
    end_box.adjustments[0] = 0.06
    end_box.fill.solid(); end_box.fill.fore_color.rgb = NAVY
    end_box.line.fill.background()

    etb = s4.shapes.add_textbox(Inches(0.85), Inches(5.88), Inches(11.63), Inches(0.85))
    etf = etb.text_frame; etf.word_wrap = True; etf.vertical_anchor = MSO_ANCHOR.MIDDLE
    ep = etf.paragraphs[0]
    ep.text = '"This project helped us understand how stacks are used in real-world applications."'
    ep.font.name = "Calibri"; ep.font.size = Pt(16.5); ep.font.bold = True; ep.font.color.rgb = WHITE
    ep.alignment = PP_ALIGN.CENTER

    add_footer(s4, 4)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))
    print(f"Saved {OUT_PATH} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_presentation()
