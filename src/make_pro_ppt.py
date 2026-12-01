"""Create a designer-grade 12-slide PowerPoint presentation."""

import json
import os
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# Minimal Apple / Modern Editorial Palette
SLATE_900 = RGBColor(0x0F, 0x17, 0x2A)
DARK = RGBColor(0x1D, 0x1D, 0x1F)
MUTED = RGBColor(0x6E, 0x6E, 0x73)
CANVAS = RGBColor(0xF5, 0xF5, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xE5, 0xE5, 0xEA)
BLUE = RGBColor(0x00, 0x71, 0xE3)
SOFT_BLUE = RGBColor(0xEB, 0xF3, 0xFE)
GREEN = RGBColor(0x15, 0x80, 0x3D)
AMBER = RGBColor(0xB4, 0x53, 0x09)
RED = RGBColor(0xB9, 0x1C, 0x1C)
FONT = "Segoe UI"


def set_bg(slide, color=CANVAS):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, kicker, title_text, slide_num):
    # Kicker
    kb = slide.shapes.add_textbox(Inches(0.75), Inches(0.32), Inches(10.0), Inches(0.3))
    kp = kb.text_frame.paragraphs[0]
    kp.text = kicker.upper()
    kp.font.name = FONT
    kp.font.size = Pt(10.5)
    kp.font.bold = True
    kp.font.color.rgb = BLUE

    # Title
    tb = slide.shapes.add_textbox(Inches(0.75), Inches(0.56), Inches(11.8), Inches(0.55))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = FONT
    p.font.size = Pt(25)
    p.font.bold = True
    p.font.color.rgb = DARK

    # Thin divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(1.16), Inches(11.83), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = BORDER
    line.line.fill.background()

    # Subtle footer + slide number
    fb = slide.shapes.add_textbox(Inches(0.75), Inches(7.05), Inches(9.0), Inches(0.3))
    fp = fb.text_frame.paragraphs[0]
    fp.text = "UML501 Machine Learning Project  ·  Punjabi News Classification Robustness"
    fp.font.name = FONT
    fp.font.size = Pt(9.5)
    fp.font.color.rgb = MUTED

    nb = slide.shapes.add_textbox(Inches(11.5), Inches(7.05), Inches(1.08), Inches(0.3))
    np_ = nb.text_frame.paragraphs[0]
    np_.alignment = PP_ALIGN.RIGHT
    np_.text = f"{slide_num:02d} / 12"
    np_.font.name = FONT
    np_.font.size = Pt(9.5)
    np_.font.bold = True
    np_.font.color.rgb = MUTED


def add_flat_card(slide, left, top, width, height, fill_color=WHITE, border_color=BORDER, top_accent=None):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.04
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    if border_color:
        card.line.color.rgb = border_color
        card.line.width = Pt(0.75)
    else:
        card.line.fill.background()

    if top_accent:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.06))
        bar.fill.solid()
        bar.fill.fore_color.rgb = top_accent
        bar.line.fill.background()
    return card


def add_badge_card(slide, left, top, width, height, badge_num, title, lines):
    add_flat_card(slide, left, top, width, height)

    # Numbered circle badge
    circ = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(left + 0.25), Inches(top + 0.25), Inches(0.42), Inches(0.42))
    circ.fill.solid()
    circ.fill.fore_color.rgb = SOFT_BLUE
    circ.line.fill.background()
    cp = circ.text_frame.paragraphs[0]
    cp.alignment = PP_ALIGN.CENTER
    cp.text = str(badge_num)
    cp.font.name = FONT
    cp.font.size = Pt(13)
    cp.font.bold = True
    cp.font.color.rgb = BLUE

    tb = slide.shapes.add_textbox(Inches(left + 0.25), Inches(top + 0.8), Inches(width - 0.5), Inches(height - 1.0))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = DARK
    p.space_after = Pt(8)

    for ln in lines:
        lp = tf.add_paragraph()
        lp.text = ln
        lp.font.name = FONT
        lp.font.size = Pt(12.5)
        lp.font.color.rgb = MUTED
        lp.space_after = Pt(6)


def add_clean_table(slide, left, top, width, height, headers, rows, font_size=11.5, col_colors=None):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    table = shape.table
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = SLATE_900
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.text = str(h)
        p.font.name = FONT
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CANVAS if r_idx % 2 == 1 else WHITE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.text = str(val)
            p.font.name = FONT
            p.font.size = Pt(font_size)
            if col_colors and (r_idx, c_idx) in col_colors:
                p.font.color.rgb = col_colors[(r_idx, c_idx)]
                p.font.bold = True
            else:
                p.font.color.rgb = DARK
                if c_idx == 0:
                    p.font.bold = True


def build():
    summary_df = pd.read_csv("results/summary_results.csv")
    aug_df = pd.read_csv("results/aug_summary_results.csv")
    with open("results/extras.json", "r", encoding="utf-8") as f:
        extras = json.load(f)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # --- SLIDE 1: SPLIT EDITORIAL HERO COVER ---
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, WHITE)
    # Right dark panel
    rp = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8.6), Inches(0), Inches(4.733), Inches(7.5))
    rp.fill.solid()
    rp.fill.fore_color.rgb = SLATE_900
    rp.line.fill.background()

    # Left title block
    pill = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85), Inches(1.45), Inches(2.8), Inches(0.38))
    pill.adjustments[0] = 0.5
    pill.fill.solid()
    pill.fill.fore_color.rgb = SOFT_BLUE
    pill.line.fill.background()
    pp = pill.text_frame.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pp.text = "UML501 · MACHINE LEARNING"
    pp.font.name = FONT
    pp.font.size = Pt(10.5)
    pp.font.bold = True
    pp.font.color.rgb = BLUE

    tb = s1.shapes.add_textbox(Inches(0.85), Inches(2.05), Inches(7.2), Inches(3.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.text = "Punjabi News\nClassification"
    p1.font.name = FONT
    p1.font.size = Pt(44)
    p1.font.bold = True
    p1.font.color.rgb = DARK
    p1.space_after = Pt(12)

    p2 = tf.add_paragraph()
    p2.text = "Robustness Under Romanization, Typos & English Code-Mixing"
    p2.font.name = FONT
    p2.font.size = Pt(18)
    p2.font.color.rgb = MUTED
    p2.space_after = Pt(32)

    p3 = tf.add_paragraph()
    p3.text = "Shivinder  ·  November 30, 2026"
    p3.font.name = FONT
    p3.font.size = Pt(13)
    p3.font.bold = True
    p3.font.color.rgb = DARK

    # Right panel KPI highlights
    for idx, (val, desc) in enumerate([
        ("4,731", "Unique Punjabi Headlines (5 Classes)"),
        ("294", "Controlled Experiment Runs (3 Seeds)"),
        ("93.7%", "Peak Clean Accuracy (Char TF-IDF)"),
        ("92.1%", "Romanized Accuracy After Augmentation"),
    ]):
        y = 1.35 + idx * 1.3
        kt = s1.shapes.add_textbox(Inches(9.15), Inches(y), Inches(3.8), Inches(1.0))
        ktf = kt.text_frame
        ktf.word_wrap = True
        kp1 = ktf.paragraphs[0]
        kp1.text = val
        kp1.font.name = FONT
        kp1.font.size = Pt(28)
        kp1.font.bold = True
        kp1.font.color.rgb = RGBColor(0x60, 0xA5, 0xFA)
        kp2 = ktf.add_paragraph()
        kp2.text = desc
        kp2.font.name = FONT
        kp2.font.size = Pt(12)
        kp2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # --- SLIDE 2: INTRODUCTION & MOTIVATION ---
    s2 = prs.slides.add_slide(blank)
    set_bg(s2)
    add_header(s2, "01 · Introduction & Motivation", "Why Clean-Text Punjabi Models Fail in the Real World", 2)

    add_flat_card(s2, 0.75, 1.38, 11.83, 1.15, fill_color=SLATE_900, border_color=None)
    rq = s2.shapes.add_textbox(Inches(1.05), Inches(1.52), Inches(11.2), Inches(0.9))
    rqtf = rq.text_frame
    rqtf.word_wrap = True
    rqp = rqtf.paragraphs[0]
    rqp.text = "RESEARCH QUESTION:  How much does classical ML accuracy drop on Punjabi news when text is Romanized, has typos, or is mixed with English — and do character n-grams and noise augmentation fix it?"
    rqp.font.name = FONT
    rqp.font.size = Pt(14)
    rqp.font.bold = True
    rqp.font.color.rgb = WHITE

    add_badge_card(s2, 0.75, 2.8, 3.78, 3.9, 1, "Romanization (Script Shift)", [
        "Users type Punjabi using Latin letters on standard QWERTY keyboards.",
        "Example: 'ਪੰਜਾਬ ਖੇਡਾਂ' → 'Punjab khedan'",
        "Gurmukhi and Latin share zero character overlap, collapsing standard models."
    ])
    add_badge_card(s2, 4.77, 2.8, 3.78, 3.9, 2, "Typographical Noise", [
        "Fast mobile typing introduces character deletions, swaps, and doubling.",
        "Evaluated at 5%, 10%, and 20% word corruption rates.",
        "Word TF-IDF fails completely on unseen misspelled tokens."
    ])
    add_badge_card(s2, 8.80, 2.8, 3.78, 3.9, 3, "English Code-Mixing", [
        "Modern regional news blends English nouns and verbs into Gurmukhi.",
        "Examples: school, police, match, government, exam, hospital.",
        "Tested using a ~105-word Punjabi → English replacement dictionary."
    ])

    # --- SLIDE 3: LITERATURE SURVEY & GAP ---
    s3 = prs.slides.add_slide(blank)
    set_bg(s3)
    add_header(s3, "02 · Literature Survey & Research Gap", "Bridging Clean Indic Benchmarks and Real-World Robustness", 3)

    add_flat_card(s3, 0.75, 1.38, 11.83, 3.95)
    add_clean_table(
        s3, 0.95, 1.55, 11.43, 3.6,
        ["Prior Work / Resource", "Scope", "Models / Focus", "Identified Gap"],
        [
            ["Early Punjabi News Papers", "180–780 articles", "Naive Bayes, SVM (clean text)", "Tiny corpora; zero noise or script-shift testing"],
            ["L3Cube-IndicNews", "12 Indic languages", "SHC, LPC, LDC + IndicBERT", "Evaluated exclusively on clean native script"],
            ["Dakshina (Google Research)", "12 South Asian languages", "Gurmukhi–Latin lexicons", "Transliteration dataset, not news classification"],
            ["BTL-Robustness (2025)", "Bangla", "LLMs under transliteration", "Evaluates LLMs, not classical ML or TF-IDF"],
            ["Script-Noise LID (2025)", "Multilingual", "25%–100% script conversion", "Language ID task, not news topic classification"],
        ],
        font_size=11.5,
    )

    add_flat_card(s3, 0.75, 5.55, 11.83, 1.15, fill_color=SOFT_BLUE, border_color=None)
    gb = s3.shapes.add_textbox(Inches(1.05), Inches(5.72), Inches(11.2), Inches(0.85))
    gtf = gb.text_frame
    gtf.word_wrap = True
    gp = gtf.paragraphs[0]
    gp.text = "Our Contribution:  First controlled 294-run comparison (7 UML501 models × Word vs. Char TF-IDF × 7 noise conditions × 3 seeds) on deduplicated Punjabi news, plus noise-augmented retraining, K-Means, Apriori & live deployment."
    gp.font.name = FONT
    gp.font.size = Pt(13)
    gp.font.bold = True
    gp.font.color.rgb = SLATE_900

    # --- SLIDE 4: DATASET INTRODUCTION (WITH NATIVE BAR VISUAL) ---
    s4 = prs.slides.add_slide(blank)
    set_bg(s4)
    add_header(s4, "03 · Dataset Introduction", "L3Cube-IndicNews Punjabi Short Headlines (Deduplicated & Leakage-Free)", 4)

    # Left: 2x2 KPI blocks
    kpis = [
        ("34,019", "Raw Rows (Train+Val+Test)"),
        ("6,899", "Unique Non-Empty Headlines"),
        ("4,731", "Selected 5-Class Dataset"),
        ("70 / 10 / 20", "Split First, Clean Second"),
    ]
    for i, (num, desc) in enumerate(kpis):
        col = i % 2
        row = i // 2
        x = 0.75 + col * 2.75
        y = 1.4 + row * 1.55
        add_flat_card(s4, x, y, 2.55, 1.35, top_accent=BLUE)
        tb = s4.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.22), Inches(2.15), Inches(1.0))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = num
        p1.font.name = FONT
        p1.font.size = Pt(24)
        p1.font.bold = True
        p1.font.color.rgb = DARK
        p2 = tf.add_paragraph()
        p2.text = desc
        p2.font.name = FONT
        p2.font.size = Pt(11)
        p2.font.color.rgb = MUTED

    add_flat_card(s4, 0.75, 4.55, 5.3, 2.15)
    nt = s4.shapes.add_textbox(Inches(1.0), Inches(4.72), Inches(4.8), Inches(1.8))
    ntf = nt.text_frame
    ntf.word_wrap = True
    np1 = ntf.paragraphs[0]
    np1.text = "Why Deduplication Was Critical"
    np1.font.name = FONT
    np1.font.size = Pt(13.5)
    np1.font.bold = True
    np1.font.color.rgb = DARK
    np1.space_after = Pt(6)
    for bullet in [
        "• Raw splits had 236 nulls and headlines repeated up to 164×.",
        "• Deduplicated before splitting → 0% train/test leakage.",
        "• Used class_weight='balanced' so larger classes don't dominate."
    ]:
        bp = ntf.add_paragraph()
        bp.text = bullet
        bp.font.name = FONT
        bp.font.size = Pt(11.5)
        bp.font.color.rgb = MUTED
        bp.space_after = Pt(3)

    # Right: Native visual horizontal bar chart of the 5 classes
    add_flat_card(s4, 6.3, 1.4, 6.28, 5.3)
    ct = s4.shapes.add_textbox(Inches(6.6), Inches(1.6), Inches(5.6), Inches(0.4))
    cp = ct.text_frame.paragraphs[0]
    cp.text = "Class Distribution (4,731 Unique Headlines)"
    cp.font.name = FONT
    cp.font.size = Pt(15)
    cp.font.bold = True
    cp.font.color.rgb = DARK

    cats = [
        ("Health", 1856, "Hospital, doctor, disease"),
        ("Crime", 1453, "Police, arrest, court"),
        ("World", 559, "Country, diplomacy, summits"),
        ("Education", 461, "School, exam, university"),
        ("Sports", 402, "Match, hockey, cricket"),
    ]
    for idx, (cname, cnt, hint) in enumerate(cats):
        y = 2.2 + idx * 0.86
        lbl = s4.shapes.add_textbox(Inches(6.6), Inches(y), Inches(1.2), Inches(0.35))
        lp = lbl.text_frame.paragraphs[0]
        lp.text = cname
        lp.font.name = FONT
        lp.font.size = Pt(12.5)
        lp.font.bold = True
        lp.font.color.rgb = DARK

        # Background track
        trk = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.85), Inches(y + 0.05), Inches(3.5), Inches(0.24))
        trk.adjustments[0] = 0.5
        trk.fill.solid()
        trk.fill.fore_color.rgb = CANVAS
        trk.line.fill.background()

        # Fill bar
        bar_w = max(0.3, 3.5 * (cnt / 1856.0))
        bar = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.85), Inches(y + 0.05), Inches(bar_w), Inches(0.24))
        bar.adjustments[0] = 0.5
        bar.fill.solid()
        bar.fill.fore_color.rgb = BLUE
        bar.line.fill.background()

        # Count
        cb = s4.shapes.add_textbox(Inches(11.45), Inches(y), Inches(0.9), Inches(0.35))
        cp2 = cb.text_frame.paragraphs[0]
        cp2.text = f"{cnt:,}"
        cp2.font.name = FONT
        cp2.font.size = Pt(12)
        cp2.font.bold = True
        cp2.font.color.rgb = DARK

        # Hint
        hb = s4.shapes.add_textbox(Inches(7.85), Inches(y + 0.32), Inches(4.0), Inches(0.28))
        hp = hb.text_frame.paragraphs[0]
        hp.text = hint
        hp.font.name = FONT
        hp.font.size = Pt(10)
        hp.font.color.rgb = MUTED

    # --- SLIDE 5: WHAT WE DID (METHODOLOGY FLOW) ---
    s5 = prs.slides.add_slide(blank)
    set_bg(s5)
    add_header(s5, "04 · Methodology", "End-to-End Pipeline: From Raw Headlines to Noise-Augmented Deployment", 5)

    flow = [
        ("01", "Clean Split", "Deduplicate & 70/10/20 split across 3 seeds"),
        ("02", "Test Noise", "Romanized, Typos (5/10/20%), Eng-Mix"),
        ("03", "TF-IDF", "Word (1–2g) vs. Char (2–5g) vectors"),
        ("04", "7 Models", "NB, LR, SVM, DT, RF, KNN, ANN (MLP)"),
        ("05", "Fix & Deploy", "4× Noise Augmentation + 2 Web Apps"),
    ]
    for i, (num, ttl, dsc) in enumerate(flow):
        x = 0.75 + i * 2.41
        add_flat_card(s5, x, 1.4, 2.22, 1.8, fill_color=SLATE_900 if i == 4 else WHITE, border_color=None if i == 4 else BORDER)
        tb = s5.shapes.add_textbox(Inches(x + 0.18), Inches(1.55), Inches(1.86), Inches(1.5))
        tf = tb.text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = num
        p0.font.name = FONT
        p0.font.size = Pt(11)
        p0.font.bold = True
        p0.font.color.rgb = RGBColor(0x60, 0xA5, 0xFA) if i == 4 else BLUE
        p1 = tf.add_paragraph()
        p1.text = ttl
        p1.font.name = FONT
        p1.font.size = Pt(14.5)
        p1.font.bold = True
        p1.font.color.rgb = WHITE if i == 4 else DARK
        p1.space_after = Pt(4)
        p2 = tf.add_paragraph()
        p2.text = dsc
        p2.font.name = FONT
        p2.font.size = Pt(11)
        p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1) if i == 4 else MUTED

    add_flat_card(s5, 0.75, 3.45, 11.83, 3.25)
    add_clean_table(
        s5, 0.95, 3.65, 11.43, 2.85,
        ["Test Condition", "How It Is Generated", "Sample Output"],
        [
            ["Clean", "Original Gurmukhi headline (digits & punctuation stripped)", "ਸ਼ੁਭਮਨ ਗਿੱਲ ਨੇ ਹੈਦਰਾਬਾਦ ਚ ਨਿਊਜ਼ੀਲੈਂਡ ਖਿਲਾਫ ਜੜਿਆ ਦੋਹਰਾ ਸੈਂਕੜਾ"],
            ["Romanized", "Rule-based Gurmukhi-to-Latin transliteration table", "shubhaman gill ne haidarabaad ch nioozeelaind khilaaph jariaa..."],
            ["Typos (5/10/20%)", "Random delete, swap, or double letter per word", "ਸ਼ੁਭਮਨ ਗਿੱਲ ਨੇ ਹੈਦਰਾਬਾਦ ਚ ਨਿਊਜ਼ੀਲੈਂਡ ਖਲਫਾ ਜੜਿਆ ਦਹਰਾ..."],
            ["English-Mix", "~105 common Punjabi words replaced with English", "Punjab government ne school students layi nava exam result..."],
            ["Combined", "Romanized + 10% word-level typos", "shubhaman gll ne hadarabaad ch nioozeelaind khilaph..."],
        ],
        font_size=11,
    )

    # --- SLIDE 6: MODEL COMPARISON & OVERFITTING CHECK ---
    s6 = prs.slides.add_slide(blank)
    set_bg(s6)
    add_header(s6, "05 · Model Evaluation & Overfitting Check", "Char TF-IDF (Seed 42): Linear Models & Regularized MLP Generalize Cleanly", 6)

    add_flat_card(s6, 0.75, 1.38, 8.05, 5.3)
    add_clean_table(
        s6, 0.95, 1.55, 7.65, 4.95,
        ["Model (Char TF-IDF)", "Train", "Test", "Gap", "Diagnosis"],
        [
            ["LogisticRegression (Web)", "97.6%", "93.3%", "4.3%", "Healthy generalization"],
            ["ANN_MLP (early_stopping)", "98.2%", "93.8%", "4.5%", "Healthy generalization"],
            ["LinearSVM", "99.7%", "93.7%", "6.1%", "Strong generalization"],
            ["NaiveBayes", "92.3%", "89.7%", "2.6%", "No overfitting"],
            ["KNN (k=5)", "93.1%", "91.0%", "2.1%", "No overfitting"],
            ["RandomForest (100 trees)", "99.6%", "85.5%", "14.1%", "Moderate overfitting"],
            ["DecisionTree", "99.8%", "73.3%", "26.5%", "Overfits sparse TF-IDF"],
        ],
        font_size=11.5,
        col_colors={
            (0, 4): GREEN, (1, 4): GREEN, (2, 4): GREEN, (3, 4): GREEN, (4, 4): GREEN,
            (5, 4): AMBER, (6, 4): RED,
        },
    )

    add_flat_card(s6, 9.05, 1.38, 3.53, 5.3, top_accent=BLUE)
    tb6 = s6.shapes.add_textbox(Inches(9.3), Inches(1.65), Inches(3.03), Inches(4.8))
    tf6 = tb6.text_frame
    tf6.word_wrap = True
    p = tf6.paragraphs[0]
    p.text = "Key Insights"
    p.font.name = FONT
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = DARK
    p.space_after = Pt(12)
    for b in [
        "Char TF-IDF beats Word TF-IDF across all 7 models (LinearSVM: 93.6% vs. 86.2%).",
        "Tree models overfit 12,000 sparse TF-IDF features by memorizing rare n-grams.",
        "LogisticRegression was deployed in our web apps because it matches peak accuracy (~93%) and outputs calibrated probabilities."
    ]:
        bp = tf6.add_paragraph()
        bp.text = "• " + b
        bp.font.name = FONT
        bp.font.size = Pt(12.5)
        bp.font.color.rgb = MUTED
        bp.space_after = Pt(12)

    # --- SLIDE 7: GRAPH 1 (TYPOS) ---
    s7 = prs.slides.add_slide(blank)
    set_bg(s7)
    add_header(s7, "06 · Typo Robustness", "Character n-grams Hold >92% Accuracy Even at 20% Word Corruption", 7)
    add_flat_card(s7, 0.75, 1.35, 11.83, 4.7)
    if os.path.exists("results/plots/1_accuracy_vs_typos.png"):
        s7.shapes.add_picture("results/plots/1_accuracy_vs_typos.png", Inches(1.05), Inches(1.45), width=Inches(11.2))
    add_flat_card(s7, 0.75, 6.18, 11.83, 0.65, fill_color=SOFT_BLUE, border_color=None)
    t7 = s7.shapes.add_textbox(Inches(1.0), Inches(6.32), Inches(11.3), Inches(0.4))
    p7 = t7.text_frame.paragraphs[0]
    p7.text = "Takeaway:  Because subword 2–5 character n-grams still match intact word stems, LinearSVM only drops 0.7% (93.6% → 92.9%) at 20% typo noise."
    p7.font.name = FONT
    p7.font.size = Pt(12.5)
    p7.font.bold = True
    p7.font.color.rgb = SLATE_900

    # --- SLIDE 8: GRAPH 2 (DROP WORD VS CHAR) ---
    s8 = prs.slides.add_slide(blank)
    set_bg(s8)
    add_header(s8, "07 · Script Shift Collapse", "Un-Augmented Models Collapse to ~45–47% Under Romanization", 8)
    add_flat_card(s8, 0.75, 1.35, 7.6, 5.35)
    if os.path.exists("results/plots/2_drop_word_vs_char.png"):
        s8.shapes.add_picture("results/plots/2_drop_word_vs_char.png", Inches(0.95), Inches(1.45), width=Inches(7.2))
    add_flat_card(s8, 8.6, 1.35, 3.98, 5.35, top_accent=RED)
    tb8 = s8.shapes.add_textbox(Inches(8.85), Inches(1.65), Inches(3.48), Inches(4.8))
    tf8 = tb8.text_frame
    tf8.word_wrap = True
    p8 = tf8.paragraphs[0]
    p8.text = "Why Romanization Fails"
    p8.font.name = FONT
    p8.font.size = Pt(16)
    p8.font.bold = True
    p8.font.color.rgb = DARK
    p8.space_after = Pt(12)
    for b in [
        "Baseline models are trained exclusively on Gurmukhi Unicode.",
        "Romanized text uses Latin characters (a–z) — zero vocabulary overlap.",
        "LinearSVM drops 93.6% → 47.4%.",
        "ANN_MLP drops 93.7% → 45.3%.",
        "English-Mix drops ~7–9% without augmentation."
    ]:
        bp = tf8.add_paragraph()
        bp.text = "• " + b
        bp.font.name = FONT
        bp.font.size = Pt(12.5)
        bp.font.color.rgb = MUTED
        bp.space_after = Pt(10)

    # --- SLIDE 9: GRAPH 3 (NOISE AUGMENTATION) ---
    s9 = prs.slides.add_slide(blank)
    set_bg(s9)
    add_header(s9, "08 · Mitigation: Noise Augmentation", "Retraining with Noisy Copies Restores >91% Accuracy Across All Scripts", 9)
    add_flat_card(s9, 0.75, 1.35, 8.15, 5.35)
    if os.path.exists("results/plots/3_noise_augmentation.png"):
        s9.shapes.add_picture("results/plots/3_noise_augmentation.png", Inches(0.95), Inches(1.85), width=Inches(7.75))
    add_flat_card(s9, 9.15, 1.35, 3.43, 5.35, fill_color=SLATE_900, border_color=None)
    tb9 = s9.shapes.add_textbox(Inches(9.4), Inches(1.65), Inches(2.93), Inches(4.8))
    tf9 = tb9.text_frame
    tf9.word_wrap = True
    p9 = tf9.paragraphs[0]
    p9.text = "Before → After"
    p9.font.name = FONT
    p9.font.size = Pt(16)
    p9.font.bold = True
    p9.font.color.rgb = WHITE
    p9.space_after = Pt(12)
    for b in [
        "LinearSVM (Char):",
        "  Romanized: 47.4% → 92.1%",
        "  Combined: 47.0% → 92.0%",
        "  Eng-Mix: 85.9% → 93.1%",
        "  Clean: 93.6% → 93.0%",
        "",
        "ANN_MLP (Char):",
        "  Romanized: 45.3% → 91.7%",
        "  Combined: 44.7% → 91.3%",
        "",
        "LogisticRegression:",
        "  Romanized: 46.1% → 91.2%",
    ]:
        bp = tf9.add_paragraph()
        bp.text = b
        bp.font.name = FONT
        bp.font.size = Pt(12)
        bp.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD) if ":" in b and "→" not in b else RGBColor(0xE2, 0xE8, 0xF0)
        bp.space_after = Pt(3)

    # --- SLIDE 10: GRAPH 4 (CONFUSION MATRICES) ---
    s10 = prs.slides.add_slide(blank)
    set_bg(s10)
    add_header(s10, "09 · Error Analysis", "Confusion Matrices: Clean Gurmukhi vs. Un-Augmented Romanized", 10)
    add_flat_card(s10, 0.75, 1.35, 11.83, 5.35)
    if os.path.exists("results/plots/4_confusion_matrices.png"):
        s10.shapes.add_picture("results/plots/4_confusion_matrices.png", Inches(1.15), Inches(1.55), width=Inches(11.0))

    # --- SLIDE 11: EXTRAS & LIVE DEPLOYMENT ---
    s11 = prs.slides.add_slide(blank)
    set_bg(s11)
    add_header(s11, "10 · Unsupervised Extras & Live Deployment", "K-Means, Apriori Pattern Mining, and Two Working Web Applications", 11)

    km = extras["kmeans"]
    add_flat_card(s11, 0.75, 1.4, 3.78, 5.3, top_accent=SLATE_900)
    t11a = s11.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(3.28), Inches(4.8))
    tf11a = t11a.text_frame
    tf11a.word_wrap = True
    p = tf11a.paragraphs[0]
    p.text = "Syllabus Extras"
    p.font.name = FONT
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = DARK
    p.space_after = Pt(10)
    for b in [
        f"K-Means (k=5) Purity: {km['Purity']*100:.1f}%",
        f"NMI: {km['NMI']}  |  ARI: {km['ARI']}",
        "Confirms headlines naturally cluster by topic without labels.",
        "Apriori: Mined top frequent 2-word co-occurrence rules per category."
    ]:
        bp = tf11a.add_paragraph()
        bp.text = "• " + b
        bp.font.name = FONT
        bp.font.size = Pt(12.5)
        bp.font.color.rgb = MUTED
        bp.space_after = Pt(8)

    add_flat_card(s11, 4.77, 1.4, 3.78, 5.3, top_accent=BLUE)
    t11b = s11.shapes.add_textbox(Inches(5.02), Inches(1.7), Inches(3.28), Inches(4.8))
    tf11b = t11b.text_frame
    tf11b.word_wrap = True
    p = tf11b.paragraphs[0]
    p.text = "App 1: Robustness Demo"
    p.font.name = FONT
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = DARK
    p.space_after = Pt(10)
    for b in [
        "URL: http://localhost:8000 (app.py)",
        "Test any Gurmukhi, Romanized, or English-mixed headline.",
        "One-click Romanize, 20% Typos, English-Mix & Combined perturbations.",
        "Displays live probability bars across all 5 categories."
    ]:
        bp = tf11b.add_paragraph()
        bp.text = "• " + b
        bp.font.name = FONT
        bp.font.size = Pt(12.5)
        bp.font.color.rgb = MUTED
        bp.space_after = Pt(8)

    add_flat_card(s11, 8.80, 1.4, 3.78, 5.3, top_accent=GREEN)
    t11c = s11.shapes.add_textbox(Inches(9.05), Inches(1.7), Inches(3.28), Inches(4.8))
    tf11c = t11c.text_frame
    tf11c.word_wrap = True
    p = tf11c.paragraphs[0]
    p.text = "App 2: Newsroom Sorter"
    p.font.name = FONT
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = DARK
    p.space_after = Pt(10)
    for b in [
        "URL: http://localhost:8001 (newsroom_app.py)",
        "Upload .CSV, .TXT, or Unicode .PDF newspapers.",
        "Font-size filtering extracts only larger headlines (skips timestamps/ads).",
        "Multi-label tagging (Primary + Secondary) & UTF-8 CSV export."
    ]:
        bp = tf11c.add_paragraph()
        bp.text = "• " + b
        bp.font.name = FONT
        bp.font.size = Pt(12.5)
        bp.font.color.rgb = MUTED
        bp.space_after = Pt(8)

    # --- SLIDE 12: LIMITATIONS & CONCLUSION ---
    s12 = prs.slides.add_slide(blank)
    set_bg(s12)
    add_header(s12, "11 · Conclusion & Limitations", "Key Takeaways and Scope of Study", 12)

    add_flat_card(s12, 0.75, 1.4, 5.8, 5.3, fill_color=SLATE_900, border_color=None)
    t12a = s12.shapes.add_textbox(Inches(1.05), Inches(1.7), Inches(5.2), Inches(4.7))
    tf12a = t12a.text_frame
    tf12a.word_wrap = True
    p = tf12a.paragraphs[0]
    p.text = "Key Conclusions"
    p.font.name = FONT
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.space_after = Pt(14)
    for num, txt in [
        ("01  ", "Char n-gram TF-IDF beats Word TF-IDF (93.7% vs. 87.3%) and resists 20% typos."),
        ("02  ", "Standard models collapse on Romanization (~45–47%) due to zero script overlap."),
        ("03  ", "Noise augmentation restores Romanized accuracy to 91.2%–92.1% without hurting clean accuracy."),
        ("04  ", "Deployed as both a live demo and a practical PDF/CSV newsroom sorter."),
    ]:
        bp = tf12a.add_paragraph()
        r1 = bp.add_run()
        r1.text = num
        r1.font.name = FONT
        r1.font.size = Pt(13)
        r1.font.bold = True
        r1.font.color.rgb = RGBColor(0x60, 0xA5, 0xFA)
        r2 = bp.add_run()
        r2.text = txt
        r2.font.name = FONT
        r2.font.size = Pt(13)
        r2.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)
        bp.space_after = Pt(12)

    add_flat_card(s12, 6.8, 1.4, 5.78, 5.3, top_accent=AMBER)
    t12b = s12.shapes.add_textbox(Inches(7.1), Inches(1.7), Inches(5.18), Inches(4.7))
    tf12b = t12b.text_frame
    tf12b.word_wrap = True
    p = tf12b.paragraphs[0]
    p.text = "Limitations & Future Work"
    p.font.name = FONT
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = DARK
    p.space_after = Pt(14)
    for b in [
        "Synthetic Romanization: Uses a rule-based table rather than crowdsourced human typing (can validate against Dakshina).",
        "Short Headlines: Headlines carry less context than full articles (LPC/LDC).",
        "Single News Source: L3Cube-IndicNews Punjabi comes from Khabarwaale.",
        "Scanned PDFs: Adding Tesseract Punjabi OCR would support image-only e-papers."
    ]:
        bp = tf12b.add_paragraph()
        bp.text = "• " + b
        bp.font.name = FONT
        bp.font.size = Pt(13)
        bp.font.color.rgb = MUTED
        bp.space_after = Pt(12)

    out_ppt = "Punjabi_News_Classification_Presentation.pptx"
    prs.save(out_ppt)
    print("Saved designer PPT:", out_ppt, "| Slides:", len(prs.slides))


if __name__ == "__main__":
    build()
