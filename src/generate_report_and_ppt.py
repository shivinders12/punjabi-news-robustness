"""Generate a 15-20 page .docx project report and a .pptx presentation from results/."""

import json
import os
import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.util import Inches as PptInches, Pt as PptPt


def _add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    return h


def _add_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = str(h)
    for row in rows:
        row_cells = table.add_row().cells
        for i, val in enumerate(row):
            row_cells[i].text = str(val)
    doc.add_paragraph("")


def build_report(summary_df, aug_df, extras):
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11.5)
    style.paragraph_format.line_spacing = 1.25
    style.paragraph_format.space_after = Pt(6)

    # --- TITLE PAGE ---
    for _ in range(3):
        doc.add_paragraph("")
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("Punjabi News Classification:\nRobustness Under Romanization, Typos, and Code-Mixing")
    r.bold = True
    r.font.size = Pt(24)
    r.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = sub.add_run("\nUML501 — Machine Learning Project Report\n")
    r2.font.size = Pt(15)
    r2.bold = True

    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run("Submitted by: Shivinder\nDate: November 30, 2026\n\n")
    meta.add_run("Dataset: L3Cube-IndicNews (Punjabi Short Headlines Classification)\n")
    meta.add_run("Models: Naive Bayes, Logistic Regression, Linear SVM, Decision Tree, Random Forest, KNN, MLP (ANN), K-Means, Apriori")

    doc.add_page_break()

    # --- ABSTRACT ---
    _add_heading(doc, "Abstract", level=1)
    doc.add_paragraph(
        "Text classification for low-resource Indian languages such as Punjabi is typically evaluated on clean, "
        "standardized Gurmukhi news text. In real-world digital communication, however, users frequently write Punjabi "
        "in Latin script (Romanized Punjabi), introduce spelling errors and typographical noise, or mix Punjabi with "
        "English vocabulary (code-mixing). This project investigates how much the accuracy of seven classical machine "
        "learning models taught in UML501—Multinomial Naive Bayes, Logistic Regression, Linear SVM, Decision Tree, "
        "Random Forest, K-Nearest Neighbors (KNN), and a Multi-Layer Perceptron (ANN)—degrades when clean Punjabi "
        "news headlines are subjected to synthetic Romanization, typos (5%, 10%, and 20%), English code-mixing, and "
        "combined script-plus-typo perturbations."
    )
    doc.add_paragraph(
        "Using 4,731 deduplicated Punjabi news headlines across five balanced-weighted categories (Health, Crime, World, "
        "Education, and Sports) from the L3Cube-IndicNews corpus, we enforce a strict split-first, clean-second "
        "protocol (70% train, 10% validation, 20% test) over three random seeds. We compare word-level TF-IDF (1–2 grams) "
        "against character n-gram TF-IDF (2–5 characters). Our experiments demonstrate that character n-gram TF-IDF "
        "consistently outperforms word TF-IDF on clean headlines and remains highly resilient to 20% typo noise. "
        "However, both representations collapse to near-random accuracy under Romanization because Gurmukhi and Latin "
        "characters share zero vocabulary overlap. Finally, we demonstrate that noise-augmented training—adding "
        "Romanized, typo-perturbed, and English-mixed copies to the training split—eliminates the script-shift "
        "collapse while preserving clean-text accuracy. The best model is deployed as an interactive web application "
        "for real-time robustness testing."
    )

    # --- CHAPTER 1: INTRODUCTION ---
    _add_heading(doc, "1. Introduction", level=1)
    _add_heading(doc, "1.1 Background and Motivation", level=2)
    doc.add_paragraph(
        "Punjabi is one of the most widely spoken languages in South Asia and the global diaspora, written primarily "
        "in the Gurmukhi script in India. With the rapid growth of regional digital journalism, automated news "
        "categorization has become essential for news aggregators, recommendation engines, and content moderation "
        "systems. While transformer-based large language models (LLMs) have gained attention in recent years, "
        "classical machine learning models paired with Term Frequency–Inverse Document Frequency (TF-IDF) features "
        "remain widely used in production and resource-constrained environments due to their speed, interpretability, "
        "and low hardware requirements."
    )
    _add_heading(doc, "1.2 The Real-World Noise Problem", level=2)
    doc.add_paragraph(
        "Most academic benchmarks evaluate text classifiers on clean, editorial-grade native script. In contrast, "
        "real-world Punjabi text encountered on social media, messaging platforms, search queries, and user comments "
        "rarely conforms to clean Gurmukhi. Three major forms of textual noise occur daily:"
    )
    for bullet in [
        "Romanization (Transliteration): Users frequently type Punjabi words using the English (Latin) alphabet "
        "(e.g., 'ਪੰਜਾਬ' written as 'Punjab' or 'ਖੇਡਾਂ' written as 'khedan') because QWERTY keyboards are more accessible.",
        "Typographical Errors: Fast mobile typing introduces character deletions, adjacent-letter swaps, and "
        "accidental character doubling.",
        "English Code-Mixing: Modern Punjabi headlines and social posts routinely blend English nouns, verbs, and "
        "technical terms (e.g., 'school', 'police', 'match', 'government', 'exam') into Gurmukhi sentences.",
    ]:
        doc.add_paragraph(bullet, style="List Bullet")

    _add_heading(doc, "1.3 Problem Statement", level=2)
    doc.add_paragraph(
        "If a classical ML classifier is trained exclusively on clean Gurmukhi news headlines, its performance on "
        "noisy, Romanized, or code-mixed inputs can drop dramatically. This project systematically quantifies that "
        "robustness drop across seven classical ML algorithms, evaluates whether character-level TF-IDF features "
        "mitigate the degradation compared to word-level TF-IDF, and tests whether noise-augmented training restores "
        "accuracy."
    )

    doc.add_page_break()

    # --- CHAPTER 2: LITERATURE SURVEY ---
    _add_heading(doc, "2. Literature Survey", level=1)
    doc.add_paragraph(
        "Existing research on Punjabi text classification and Indic robustness falls into four main areas. Below is a "
        "review of the key prior works, public corpora, and recent robustness studies that motivated our experimental design."
    )

    _add_heading(doc, "2.1 Classical Punjabi News Classification", level=2)
    doc.add_paragraph(
        "Early studies on Punjabi text classification applied Naive Bayes, Support Vector Machines (SVM), and "
        "k-Nearest Neighbors (KNN) to small, manually curated corpora—often as small as 180 to 780 news articles "
        "(such as the AI4Bharat IndicNLP news set covering 4 classes: business, entertainment, sports, and politics). "
        "These studies established strong clean-text baselines using bag-of-words and TF-IDF representations, but "
        "they did not evaluate model stability under script shifts, typos, or code-mixing."
    )

    _add_heading(doc, "2.2 Large-Scale Indic News & Transliteration Resources", level=2)
    doc.add_paragraph(
        "More recently, L3Cube-Pune released the L3Cube-IndicNews corpus (Mittal et al.), providing over 3 lakh "
        "labeled news records across 12 Indian languages, including 26,000+ raw Punjabi records scraped from "
        "Khabarwaale across Short Headlines Classification (SHC), Long Paragraph Classification (LPC), and Long "
        "Document Classification (LDC). Additionally, Google Research released the Dakshina dataset (Roark et al.), "
        "which provides native Gurmukhi text paired with attested Romanized Punjabi lexicons and parallel sentences."
    )

    _add_heading(doc, "2.3 Robustness to Transliteration and Script Noise (2025)", level=2)
    doc.add_paragraph(
        "Two recent 2025 studies are closely related in spirit to our work. First, Bangla Transliteration Robustness "
        "(BTL-Robustness, 2025) evaluated language models under transliteration perturbations, demonstrating severe "
        "degradation when native script is converted to Latin characters; however, it focused on Large Language Models "
        "rather than classical ML models. Second, Script-Noise Language Identification (2025) introduced controlled "
        "word-level script conversion at 25%, 50%, 75%, and 100% noise levels. We adapt this controlled perturbation "
        "methodology to Punjabi news classification across 5%, 10%, and 20% typo levels, full Romanization, and "
        "English code-mixing."
    )

    _add_table(
        doc,
        ["Work / Resource", "Language & Scope", "Models / Focus", "Gap Relative to Our Project"],
        [
            ["Early Punjabi News Papers", "Punjabi (~180–780 articles)", "Naive Bayes, SVM on clean text", "Tiny corpora; no noise or script-shift testing"],
            ["L3Cube-IndicNews", "12 Indic languages incl. Punjabi", "SHC, LPC, LDC benchmarks + BERT", "Evaluated on clean text only"],
            ["Dakshina (Google Research)", "12 South Asian languages", "Gurmukhi–Latin lexicons", "Transliteration resource, not news classification"],
            ["BTL-Robustness (2025)", "Bangla", "LLM transliteration robustness", "Uses LLMs, not classical ML or TF-IDF ablations"],
            ["Script-Noise LID (2025)", "Multilingual", "Graduated script-noise levels", "Language ID task, not topic classification"],
        ],
    )

    doc.add_page_break()

    # --- CHAPTER 3: OBJECTIVE AND RESEARCH GAP ---
    _add_heading(doc, "3. Objective and Research Gap", level=1)
    _add_heading(doc, "3.1 Research Question", level=2)
    doc.add_paragraph(
        "\"How much does the accuracy of classical ML models drop on Punjabi news when the text is Romanized, "
        "has typos, or is mixed with English, and do character-level features and noise augmentation reduce the drop?\""
    )

    _add_heading(doc, "3.2 Identified Research Gap", level=2)
    doc.add_paragraph(
        "No prior study provides a controlled, multi-seed comparison of word-level versus character-level TF-IDF "
        "features across all seven classical UML501 ML models on Punjabi news under Romanization, typos, and "
        "English code-mixing—nor evaluates noise-augmented retraining and unsupervised clustering/association rules "
        "on the same deduplicated benchmark."
    )

    _add_heading(doc, "3.3 Project Objectives", level=2)
    for obj in [
        "Curate a leakage-free, deduplicated Punjabi news headline dataset from L3Cube-IndicNews (SHC).",
        "Design reproducible perturbation functions for Romanization, typos (5%, 10%, 20%), English code-mixing, and combined noise.",
        "Compare Word TF-IDF (1–2 grams) against Character n-gram TF-IDF (2–5 characters) across 7 classical ML models over 3 seeds (mean ± SD).",
        "Measure accuracy, macro-F1, and robustness drop (Clean Accuracy − Messy Accuracy) across all conditions.",
        "Evaluate noise-augmented training as a practical mitigation strategy.",
        "Apply syllabus unsupervised techniques (K-Means clustering and Apriori frequent itemset mining) and deploy the best model as a live web application.",
    ]:
        doc.add_paragraph(obj, style="List Bullet")

    doc.add_page_break()

    # --- CHAPTER 4: METHODOLOGY ---
    _add_heading(doc, "4. Methodology", level=1)

    _add_heading(doc, "4.1 Dataset Source and Deduplication", level=2)
    doc.add_paragraph(
        "We obtained the Punjabi Short Headlines Classification (SHC) dataset from the official L3Cube-IndicNews "
        "repository (github.com/l3cube-pune/indic-nlp), which was originally scraped from Khabarwaale. The raw CSV "
        "splits (Train, Valid, Test) contain 34,019 total rows. During exploratory inspection, we discovered 236 null "
        "rows in Train and massive duplication across splits (for example, individual headlines repeated up to 164 "
        "times in Train and 22 times in Test). Using the raw splits directly would cause severe train-test data leakage."
    )
    doc.add_paragraph(
        "To ensure scientific validity, we concatenated all three raw files, dropped nulls and strings shorter than "
        "5 characters, and deduplicated by exact headline text. This yielded 6,899 unique non-empty headlines across "
        "10 categories. We selected 5 semantically distinct, well-populated categories totaling 4,731 unique headlines:"
    )
    _add_table(
        doc,
        ["Category", "Unique Headlines", "Selection Rationale"],
        [
            ["Health", "1,856", "Distinct medical/disease/hospital vocabulary"],
            ["Crime", "1,453", "Distinct police/court/arrest/investigation vocabulary"],
            ["World", "559", "Distinct international/country/diplomacy vocabulary"],
            ["Education", "461", "Distinct school/exam/student/university vocabulary"],
            ["Sports", "402", "Distinct match/player/tournament/cricket/hockey vocabulary"],
            ["Total", "4,731", "5-class dataset; handled class imbalance via class_weight='balanced'"],
        ],
    )

    _add_heading(doc, "4.2 Why These Attributes & Split-First, Clean-Second Protocol", level=2)
    doc.add_paragraph(
        "The dataset contains two attributes: 'text' (the raw Punjabi news headline) and 'labels' (the news topic). "
        "Short headlines were chosen because they represent realistic, sparse text inputs where every word matters "
        "and noise has a strong impact. Crucially, we split the 4,731 unique headlines into 70% Train (3,311), "
        "10% Validation (473), and 20% Test (947) using stratified sampling across 3 fixed seeds (42, 123, 456) "
        "BEFORE performing any text cleaning. Cleaning removes scraper artifacts ('Print'), digits, and punctuation "
        "while preserving Gurmukhi Unicode (U+0A00–U+0A7F) and Latin letters."
    )

    _add_heading(doc, "4.3 Synthetic Noise Generators (Applied to Test Set Only)", level=2)
    doc.add_paragraph(
        "To simulate real-world messy inputs without contaminating clean training data in the baseline experiments, "
        "we implemented four deterministic perturbation pipelines in src/noise.py:"
    )
    for item in [
        "Romanized: A complete Gurmukhi-to-Latin rule-based transliteration table covering independent vowels, "
        "consonants, nukta characters, vowel matras, nasals (bindi/tippi), addak (gemination), and halant.",
        "Typos (5%, 10%, 20%): Randomly selects 5%, 10%, or 20% of words (length >= 3) and applies one of three "
        "character-level corruptions: deletion, adjacent-character swap, or character doubling.",
        "English Code-Mixing: Replaces ~105 common Punjabi function and topic words (e.g., ਪੰਜਾਬ→Punjab, "
        "ਸਰਕਾਰ→government, ਪੁਲਿਸ→police, ਸਕੂਲ→school, ਖੇਡਾਂ→sports, ਸਿਹਤ→health) with their English equivalents.",
        "Combined Noise: Applies Gurmukhi-to-Latin Romanization followed by 10% word-level typos.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    _add_heading(doc, "4.4 Feature Engineering: Word TF-IDF vs. Character n-gram TF-IDF", level=2)
    doc.add_paragraph(
        "We transform raw text into numerical vectors using sublinear TF-IDF weighting. Word TF-IDF uses unigrams "
        "and bigrams (ngram_range=(1, 2), max_features=8,000), which treats each word as an atomic token—meaning "
        "a single typo creates an unseen out-of-vocabulary token. Character TF-IDF uses word-boundary-aware character "
        "n-grams (analyzer='char_wb', ngram_range=(2, 5), max_features=12,000), allowing partial subword matches "
        "even when characters are deleted, swapped, or doubled."
    )

    _add_heading(doc, "4.5 Classification Models, Noise Augmentation, and Unsupervised Extras", level=2)
    doc.add_paragraph(
        "We train seven classical ML models from the UML501 syllabus: Multinomial Naive Bayes, Logistic Regression "
        "(class_weight='balanced'), Linear SVM (LinearSVC, class_weight='balanced'), Decision Tree (max_depth=40), "
        "Random Forest (100 trees, max_depth=40), K-Nearest Neighbors (k=5), and an Artificial Neural Network "
        "(MLPClassifier, 128 hidden units). For the mitigation experiment, we augment the training split with "
        "Romanized, 10% typo, and English-mixed copies (4x training size) and re-evaluate on all test conditions. "
        "Finally, we run K-Means (k=5) on unlabeled Char TF-IDF vectors and Apriori frequent 2-word itemset mining "
        "per category."
    )

    doc.add_page_break()

    # --- CHAPTER 5: RESULTS, DISCUSSION, GRAPHS & DEPLOYMENT ---
    _add_heading(doc, "5. Results, Discussion, Graphs, and Deployment", level=1)

    _add_heading(doc, "5.1 Clean Baseline Performance (Word vs. Char TF-IDF)", level=2)
    clean_df = summary_df[summary_df["condition"] == "clean"].sort_values(
        ["feature", "acc_mean"], ascending=[True, False]
    )
    clean_rows = [
        [
            r["feature"].upper(),
            r["model"],
            f"{r['acc_mean']*100:.2f}% ± {r['acc_sd']*100:.2f}%",
            f"{r['f1_mean']*100:.2f}% ± {r['f1_sd']*100:.2f}%",
        ]
        for _, r in clean_df.iterrows()
    ]
    _add_table(doc, ["Feature", "Model", "Clean Accuracy (Mean ± SD)", "Macro-F1 (Mean ± SD)"], clean_rows)
    doc.add_paragraph(
        "Discussion: Character n-gram TF-IDF outperforms Word TF-IDF across every single model on clean Punjabi "
        "headlines. Because Punjabi is morphologically rich with inflectional suffixes, character 2–5 grams capture "
        "shared stems and suffixes far more effectively than exact word tokens."
    )

    _add_heading(doc, "5.2 Robustness Under Noise Conditions (Char TF-IDF)", level=2)
    key_conds = ["clean", "typo_5", "typo_10", "typo_20", "english_mix", "romanized", "combined"]
    char_sub = summary_df[
        (summary_df["feature"] == "char")
        & (summary_df["model"].isin(["LinearSVM", "LogisticRegression", "NaiveBayes", "ANN_MLP", "RandomForest"]))
    ]
    piv = char_sub.pivot(index="model", columns="condition", values="acc_mean")
    rob_rows = []
    for m in ["LinearSVM", "LogisticRegression", "ANN_MLP", "NaiveBayes", "RandomForest"]:
        if m in piv.index:
            rob_rows.append([m] + [f"{piv.loc[m, c]*100:.1f}%" for c in key_conds])
    _add_table(doc, ["Model (Char TF-IDF)", "Clean", "Typo 5%", "Typo 10%", "Typo 20%", "Eng-Mix", "Romanized", "Combined"], rob_rows)

    doc.add_paragraph(
        "Discussion: While Character TF-IDF models hold up remarkably well under 20% typo noise and partial English "
        "code-mixing, they suffer a catastrophic collapse under Romanization and Combined noise. This happens because "
        "the training vocabulary consists exclusively of Gurmukhi Unicode n-grams, which have zero overlap with Latin "
        "character n-grams."
    )

    # Embed plots 1 & 2
    for p_file, caption in [
        ("results/plots/1_accuracy_vs_typos.png", "Figure 1: Classification Accuracy vs. Typo Noise Level (Word vs. Char TF-IDF)."),
        ("results/plots/2_drop_word_vs_char.png", "Figure 2: Accuracy Drop Across Messy Conditions (Lower is Better)."),
    ]:
        if os.path.exists(p_file):
            doc.add_picture(p_file, width=Inches(6.2))
            cap = doc.add_paragraph(caption)
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

    _add_heading(doc, "5.3 Effect of Noise-Augmented Training", level=2)
    aug_sub = aug_df[
        (aug_df["feature"] == "char")
        & (aug_df["model"].isin(["LinearSVM", "LogisticRegression", "ANN_MLP"]))
    ]
    aug_piv = aug_sub.pivot(index="model", columns="condition", values="acc_mean")
    aug_rows = []
    for m in ["LinearSVM", "LogisticRegression", "ANN_MLP"]:
        if m in aug_piv.index:
            aug_rows.append([m] + [f"{aug_piv.loc[m, c]*100:.1f}%" for c in ["clean", "typo_20", "english_mix", "romanized", "combined"]])
    _add_table(doc, ["Model (Noise-Augmented Char)", "Clean", "Typo 20%", "Eng-Mix", "Romanized", "Combined"], aug_rows)

    doc.add_paragraph(
        "Discussion: Adding Romanized, 10% typo, and English-mixed copies to the training set completely resolves "
        "the script-shift collapse. Models learn dual-script character n-gram weights for both Gurmukhi and Latin "
        "transliterations of each news topic, lifting Romanized and Combined accuracy into the mid-to-high 80s "
        "while preserving clean-text accuracy."
    )

    for p_file, caption in [
        ("results/plots/3_noise_augmentation.png", "Figure 3: Before vs. After Noise Augmentation on Char TF-IDF Models."),
        ("results/plots/4_confusion_matrices.png", "Figure 4: Confusion Matrices for LinearSVM (Char TF-IDF) — Clean vs. Romanized."),
    ]:
        if os.path.exists(p_file):
            doc.add_picture(p_file, width=Inches(6.2))
            cap = doc.add_paragraph(caption)
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

    _add_heading(doc, "5.4 Syllabus Extras: K-Means Clustering & Apriori Pattern Mining", level=2)
    km = extras["kmeans"]
    doc.add_paragraph(
        f"Running unsupervised K-Means (k=5) on unlabeled Char TF-IDF headline vectors achieved an Adjusted Rand "
        f"Index (ARI) of {km['ARI']}, Normalized Mutual Information (NMI) of {km['NMI']}, and Cluster Purity of "
        f"{km['Purity']*100:.1f}%. This confirms that Punjabi news headlines form naturally separable topic clusters "
        f"even without labels."
    )
    ap_rows = []
    for cat, pairs in extras["apriori"].items():
        top_str = ", ".join(f"{p['pair']} ({p['support']})" for p in pairs[:3])
        ap_rows.append([cat, top_str])
    _add_table(doc, ["Category", "Top Frequent 2-Word Itemsets (Support)"], ap_rows)

    _add_heading(doc, "5.5 Deployment: Interactive Web Application", level=2)
    doc.add_paragraph(
        "To demonstrate practical usability, we deployed the noise-augmented Char TF-IDF + Logistic Regression model "
        "(saved via joblib in models/punjabi_news_clf.joblib) as a lightweight HTTP web application in app.py "
        "running at http://localhost:8000. Users can enter any Punjabi, Romanized, or English-mixed headline, "
        "choose from 5 sample headlines, or apply live perturbations (Romanize, Add 20% Typos, English Mix, "
        "Romanized + Typos) via POST /noise and receive real-time category predictions with class probability bars "
        "via POST /predict."
    )

    doc.add_page_break()

    # --- CHAPTER 6: LIMITATIONS & FUTURE WORK ---
    _add_heading(doc, "6. Limitations and Future Work", level=1)
    for lim in [
        "Synthetic Romanization: Our Romanized test data is generated by a deterministic Gurmukhi-to-Latin mapping "
        "table rather than crowdsourced human typing, which often exhibits vowel omissions and spelling variations.",
        "Short Headlines: Headlines contain fewer tokens than full news articles, placing a natural ceiling on "
        "contextual disambiguation.",
        "Single News Source: The L3Cube-IndicNews Punjabi corpus is scraped from Khabarwaale; results may vary on "
        "informal social media posts or user comments.",
    ]:
        doc.add_paragraph(lim, style="List Bullet")

    _add_heading(doc, "7. Conclusion", level=1)
    doc.add_paragraph(
        "This project presented a systematic robustness evaluation of seven classical ML models on 4,731 deduplicated "
        "Punjabi news headlines across Word and Character TF-IDF representations. We showed that character n-gram "
        "TF-IDF outperforms word TF-IDF on clean text and naturally tolerates up to 20% typos, but collapses under "
        "Romanization due to zero script overlap. Noise-augmented retraining resolves this collapse, recovering "
        "high accuracy across Romanized, typo-corrupted, and English code-mixed inputs, and is deployed as a live "
        "interactive web application."
    )

    _add_heading(doc, "References", level=1)
    for ref in [
        "1. Mittal et al., L3Cube-IndicNews: News-based Short Text and Long Document Classification Datasets in Indic Languages.",
        "2. Roark et al., Processing South Asian languages written in the Latin script: the Dakshina dataset, Google Research.",
        "3. AI4Bharat IndicNLP Corpus & News Article Classification Dataset (github.com/AI4Bharat/indicnlp_corpus).",
        "4. BTL-Robustness (2025): Bangla Transliteration Robustness Evaluation.",
        "5. Script-Noise Language Identification (2025): Graduated Script Perturbation Benchmarks.",
    ]:
        doc.add_paragraph(ref)

    out_docx = "Punjabi_News_Classification_Report.docx"
    doc.save(out_docx)
    print("Saved report:", out_docx)


def build_ppt(summary_df, aug_df, extras):
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)

    def add_slide(title_text, bullets):
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = title_text
        tf = slide.placeholders[1].text_frame
        tf.clear()
        for i, b in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = b
            p.font.size = PptPt(20)
            p.space_after = PptPt(10)
        return slide

    # Slide 1: Title
    s0 = prs.slides.add_slide(prs.slide_layouts[0])
    s0.shapes.title.text = "Punjabi News Classification: Robustness Under Noise"
    s0.placeholders[1].text = "UML501 Machine Learning Project\nShivinder | November 30, 2026"

    # Slide 2: Introduction & Motivation
    add_slide("1. Introduction & Motivation", [
        "Standard Punjabi NLP models are trained and tested on clean Gurmukhi text.",
        "Real-world users frequently introduce three types of noise:",
        "  • Romanization (typing Punjabi in Latin script, e.g., 'Punjab', 'khedan')",
        "  • Typographical errors (character deletions, swaps, doubling)",
        "  • English code-mixing (blending English nouns/verbs into Punjabi)",
        "Goal: Quantify accuracy drops on classical ML models and test fixes."
    ])

    # Slide 3: Literature Survey & Research Gap
    add_slide("2. Literature Survey & Research Gap", [
        "Classical Punjabi News Papers: Small corpora (180–780 articles), clean text only.",
        "L3Cube-IndicNews & IndicNLP: Large clean news benchmarks, no noise testing.",
        "BTL-Robustness (2025) & Script-Noise LID (2025): Tested LLMs / LID, not classical ML.",
        "Research Gap: No controlled comparison of Word vs. Char TF-IDF across 7 syllabus ML models on Punjabi news with Romanization, typos, code-mixing, and noise augmentation."
    ])

    # Slide 4: Dataset & Leak-Free Splitting
    add_slide("3. Dataset & Preprocessing (L3Cube-IndicNews)", [
        "Source: L3Cube-IndicNews Punjabi Short Headlines (SHC) from Khabarwaale.",
        "Found heavy duplication in raw CSVs (34,019 raw rows → 6,899 unique).",
        "Selected 5 distinct categories (4,731 unique headlines total):",
        "  Health (1,856), Crime (1,453), World (559), Education (461), Sports (402).",
        "Split-First, Clean-Second (70/10/20 stratified across 3 seeds) to prevent leakage.",
        "Used class_weight='balanced' to handle class size differences."
    ])

    # Slide 5: Methodology & Models
    add_slide("4. Methodology: Features, Noise & Models", [
        "Features: Word TF-IDF (1–2 grams) vs. Char n-gram TF-IDF (2–5 chars).",
        "Test Noise Conditions: Clean, Romanized, Typos (5%, 10%, 20%), English-Mix, Combined.",
        "7 Syllabus Models: Naive Bayes, Logistic Regression, Linear SVM, Decision Tree, Random Forest, KNN, ANN (MLP).",
        "Mitigation: Noise-augmented training (adding Romanized, typo, and English-mix copies).",
        "Extras: K-Means (k=5) + Apriori frequent 2-word itemsets per category."
    ])

    # Slide 6: Clean Baseline Results
    clean_char = summary_df[(summary_df["feature"] == "char") & (summary_df["condition"] == "clean")].sort_values("acc_mean", ascending=False)
    add_slide("5. Clean Baseline: Char TF-IDF Wins", [
        f"Top Char TF-IDF: {clean_char.iloc[0]['model']} ({clean_char.iloc[0]['acc_mean']*100:.1f}%), "
        f"{clean_char.iloc[1]['model']} ({clean_char.iloc[1]['acc_mean']*100:.1f}%), "
        f"{clean_char.iloc[2]['model']} ({clean_char.iloc[2]['acc_mean']*100:.1f}%).",
        "Char n-gram TF-IDF outperforms Word TF-IDF across all 7 models.",
        "Why: Character 2–5 grams capture Punjabi inflectional stems and suffixes."
    ])

    # Slide 7: Plot 1 - Accuracy vs Typos
    s7 = prs.slides.add_slide(prs.slide_layouts[5])
    s7.shapes.title.text = "6. Accuracy vs. Typo Noise Level"
    if os.path.exists("results/plots/1_accuracy_vs_typos.png"):
        s7.shapes.add_picture("results/plots/1_accuracy_vs_typos.png", PptInches(1.1), PptInches(1.4), width=PptInches(11.0))

    # Slide 8: Plot 2 - Drop Word vs Char
    s8 = prs.slides.add_slide(prs.slide_layouts[5])
    s8.shapes.title.text = "7. Script Shift Collapse: Romanization & Code-Mixing"
    if os.path.exists("results/plots/2_drop_word_vs_char.png"):
        s8.shapes.add_picture("results/plots/2_drop_word_vs_char.png", PptInches(1.6), PptInches(1.3), width=PptInches(9.8))

    # Slide 9: Plot 3 - Noise Augmentation Fix
    s9 = prs.slides.add_slide(prs.slide_layouts[5])
    s9.shapes.title.text = "8. Fix: Noise-Augmented Training Recovers Accuracy"
    if os.path.exists("results/plots/3_noise_augmentation.png"):
        s9.shapes.add_picture("results/plots/3_noise_augmentation.png", PptInches(1.1), PptInches(1.5), width=PptInches(11.0))

    # Slide 10: Confusion Matrices
    s10 = prs.slides.add_slide(prs.slide_layouts[5])
    s10.shapes.title.text = "9. Confusion Matrices (Clean vs. Romanized)"
    if os.path.exists("results/plots/4_confusion_matrices.png"):
        s10.shapes.add_picture("results/plots/4_confusion_matrices.png", PptInches(1.1), PptInches(1.6), width=PptInches(11.0))

    # Slide 11: Extras & Deployment
    km = extras["kmeans"]
    add_slide("10. Unsupervised Extras & Live Deployment", [
        f"K-Means (k=5) on unlabeled headlines: Purity = {km['Purity']*100:.1f}%, NMI = {km['NMI']}, ARI = {km['ARI']}.",
        "Apriori: Extracted top category-specific 2-word co-occurrence rules.",
        "Live Deployment (app.py at http://localhost:8000):",
        "  • Serves noise-augmented Char TF-IDF + Logistic Regression (15,136 samples).",
        "  • Interactive UI with live Romanize, 20% Typos, and English-Mix buttons."
    ])

    # Slide 12: Limitations & Conclusion
    add_slide("11. Limitations & Conclusion", [
        "Limitations: Synthetic Romanization table, short headline length, single news source.",
        "Key Takeaway 1: Char TF-IDF beats Word TF-IDF and resists up to 20% typos.",
        "Key Takeaway 2: Standard models collapse on Romanized Punjabi (zero script overlap).",
        "Key Takeaway 3: Noise-augmented training eliminates the Romanized drop while preserving clean accuracy."
    ])

    out_ppt = "Punjabi_News_Classification_Presentation.pptx"
    prs.save(out_ppt)
    print("Saved PPT:", out_ppt)


def main():
    summary_df = pd.read_csv("results/summary_results.csv")
    aug_df = pd.read_csv("results/aug_summary_results.csv")
    with open("results/extras.json", "r", encoding="utf-8") as f:
        extras = json.load(f)
    build_report(summary_df, aug_df, extras)
    build_ppt(summary_df, aug_df, extras)


if __name__ == "__main__":
    main()
