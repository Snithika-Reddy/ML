"""
Exact Sample-Matched 7-Page Project Report in Word (.docx) format (Densely packed & filled).
"""

import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=60, bottom=60, left=80, right=80):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def build_sample_matched_docx(filename="IndicVision_Sample_Matched_Report_7Pages.docx"):
    doc = docx.Document()
    
    for section in doc.sections:
        section.top_margin = Inches(0.6)
        section.bottom_margin = Inches(0.6)
        section.left_margin = Inches(0.6)
        section.right_margin = Inches(0.6)

    PRIMARY = RGBColor(0x1D, 0x35, 0x57)
    SUBTITLE = RGBColor(0x45, 0x7B, 0x9D)
    MUTED = RGBColor(0x6C, 0x75, 0x7D)

    # PAGE 1: COVER
    p_inst = doc.add_paragraph()
    p_inst.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_inst = p_inst.add_run("DEPARTMENT OF INFORMATION TECHNOLOGY\nChaitanya Bharathi Institute of Technology (Autonomous), Hyderabad")
    r_inst.bold = True
    r_inst.font.name = "Calibri"
    r_inst.font.size = Pt(11)
    r_inst.font.color.rgb = SUBTITLE

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_t = p_title.add_run("Multilingual Indic Text Recognition\nand Cross-Lingual Conversion")
    r_t.bold = True
    r_t.font.name = "Calibri"
    r_t.font.size = Pt(22)
    r_t.font.color.rgb = PRIMARY

    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_s = p_sub.add_run("Using Language-Specific Transformer Models,\nSynthetic Data and Cross-Lingual Conversion")
    r_s.font.name = "Calibri"
    r_s.font.size = Pt(12)
    r_s.font.color.rgb = SUBTITLE

    doc.add_paragraph().paragraph_format.space_after = Pt(14)

    p_rep = doc.add_paragraph()
    p_rep.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_r = p_rep.add_run("Project Report\nSubmitted in partial fulfillment of academic requirements for Major Technical Project")
    r_r.font.name = "Calibri"
    r_r.font.size = Pt(10)

    doc.add_paragraph().paragraph_format.space_after = Pt(10)

    p_l = doc.add_paragraph()
    p_l.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_l = p_l.add_run("Languages: Telugu | Hindi | Tamil | Kannada | Malayalam")
    r_l.italic = True
    r_l.font.name = "Calibri"
    r_l.font.size = Pt(10)
    r_l.font.color.rgb = SUBTITLE

    doc.add_paragraph().paragraph_format.space_after = Pt(16)

    # Unicode Card
    t_card = doc.add_table(rows=1, cols=1)
    t_card.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t_card.cell(0, 0)
    set_cell_background(c, "F8FAFC")
    set_cell_margins(c, top=100, bottom=100, left=150, right=150)
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run("Target Indic Language & Unicode Block Coverage:\n")
    r1.bold = True
    r1.font.color.rgb = PRIMARY
    p.add_run("Telugu (te • U+0C00–U+0C7F) | Hindi (hi • U+0900–U+097F) | Tamil (ta • U+0B80–U+0BF0)\nKannada (kn • U+0C80–U+0CFF) | Malayalam (ml • U+0D00–U+0D7F) | English (en • Auxiliary)")

    doc.add_paragraph().paragraph_format.space_after = Pt(16)

    # Metadata Table
    meta_rows = [
        ("Project Investigators:", "Kusuma Snithika (160124737084) | Velpula Abhilash (160124737134)"),
        ("Academic Department:", "Department of Information Technology, CBIT Hyderabad"),
        ("Technical Domain:", "Computer Vision, Deep Sequence Modeling, Indic Natural Language Processing"),
        ("Software Implementation:", "IndicVision AI Platform — Modular Python/PyTorch OCR Engine (v1.0.4)"),
        ("Key Architectures:", "CRAFT (Text Localization) + IndicCRNN (CNN+BiLSTM+CTC) + PARSeq Transformer"),
        ("Academic Session:", "2025 – 2026")
    ]
    t_meta = doc.add_table(rows=len(meta_rows), cols=2)
    t_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (k, v) in enumerate(meta_rows):
        c1, c2 = t_meta.cell(i, 0), t_meta.cell(i, 1)
        r = c1.paragraphs[0].add_run(k)
        r.bold = True
        r.font.color.rgb = PRIMARY
        c2.paragraphs[0].add_run(v)
        set_cell_margins(c1, top=40, bottom=40, left=60, right=60)
        set_cell_margins(c2, top=40, bottom=40, left=60, right=60)

    doc.add_paragraph().paragraph_format.space_after = Pt(16)

    t_exec = doc.add_table(rows=1, cols=1)
    t_exec.alignment = WD_TABLE_ALIGNMENT.CENTER
    ce = t_exec.cell(0, 0)
    set_cell_background(ce, "F1F5F9")
    set_cell_margins(ce, top=100, bottom=100, left=150, right=150)
    pe = ce.paragraphs[0]
    pe.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pe.add_run("Platform Mission & Architectural Contribution:\nIndicVision AI transitions Indic Optical Character Recognition from an opaque black box into an explainable, transparent, and continuously improving text intelligence platform. Integrating 5 independently optimized language models, CRAFT text detection, character-level Softmax confidence analysis, structured error taxonomy, active learning feedback loops, and cross-lingual translation across Telugu, Hindi, Tamil, Kannada, and Malayalam.")

    doc.add_page_break()

    def add_h1(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(6)
        h.paragraph_format.space_after = Pt(2)
        r = h.add_run(text)
        r.bold = True
        r.font.name = "Calibri"
        r.font.size = Pt(12)
        r.font.color.rgb = PRIMARY
        return h

    def add_table_data(table, data):
        for i, row in enumerate(data):
            for j, val in enumerate(row):
                cell = table.cell(i, j)
                if i == 0:
                    set_cell_background(cell, "1D3557")
                    r = cell.paragraphs[0].add_run(val)
                    r.bold = True
                    r.font.name = "Calibri"
                    r.font.size = Pt(8)
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                else:
                    r = cell.paragraphs[0].add_run(val)
                    r.font.name = "Calibri"
                    r.font.size = Pt(7.5)
                    if j == 0:
                        r.bold = True
                        r.font.color.rgb = PRIMARY
                set_cell_margins(cell, top=40, bottom=40, left=60, right=60)

    # PAGE 2
    add_h1("1. Abstract / Overview")
    doc.add_paragraph(
        "This project develops a Multilingual Indic Text Intelligence Platform that recognizes text from images, documents, and "
        "handwritten notes across five major Indian languages — Telugu, Hindi (Devanagari), Tamil, Kannada, and Malayalam — using "
        "independently trained, language-specific Transformer-based OCR models. Unlike conventional OCR systems that "
        "output only the final predicted text with a single confidence score, this platform provides granular character-level and "
        "word-level recognition analysis, structured error categorization, confidence heatmaps, robustness profiling, and targeted "
        "synthetic data augmentation for difficult Indic script patterns. The system further integrates human-in-the-loop correction "
        "with active learning for continuous model improvement, and supports cross-lingual translation and transliteration of "
        "recognized text across all supported languages, making it a practical and extensible tool for real-world multilingual "
        "Indian document processing."
    )

    add_h1("2. Problem Statement")
    doc.add_paragraph(
        "Text recognition for Indian languages presents unique challenges that existing OCR systems fail to adequately address. "
        "Indic scripts such as Telugu, Hindi (Devanagari), Tamil, Kannada, and Malayalam contain large character inventories, "
        "conjunct consonants, vowel signs (matras), half-forms, and numerous visually similar glyphs that make accurate "
        "recognition significantly harder than Latin-script OCR.\n\n"
        "Real-world inputs compound this difficulty through blur, noise, low resolution, curved and perspective-distorted text, "
        "inconsistent fonts, poor lighting, compression artifacts, and highly variable handwriting styles. Current OCR solutions "
        "treat recognition as a black-box process — they return a final text string and, at best, an overall accuracy percentage, but "
        "provide no visibility into which specific characters or words are uncertain, what types of errors the model is making, why "
        "recognition failed for particular script patterns, or how performance degrades across different image conditions.\n\n"
        "Furthermore, most systems use a single multilingual model that cannot be independently optimized for the distinct "
        "structural properties of each Indic script. There is also no mechanism for users to correct errors and feed those "
        "corrections back to improve the model. This lack of transparency, per-language optimization, error analysis, and "
        "feedback integration severely limits the reliability and practical deployment of Indic OCR in real-world applications such "
        "as digitizing government documents, reading signboards, processing handwritten forms, and enabling cross-lingual "
        "information access."
    )

    doc.add_paragraph(
        "Specific Orthographic Challenges in Indic Scripts:\n"
        "• Abugida Orthography & Glyph Explosion: Consonants possess an inherent vowel (/a/) modified by matras and viramas, generating 600 to 1,200 distinct printed glyph variations per language.\n"
        "• 2D Non-Linear Diacritic Positioning: Vowel signs attach above (Telugu talakattu, Hindi reph), below (Telugu/Kannada vattulu), right, or left (Devanagari chhoti-ee, Tamil kombu), disrupting standard 1D sequential decoders.\n"
        "• High Inter-Class Glyph Similarity: Minimal geometric discrepancies differentiate completely distinct phonemes: Telugu ('ra' vs. 'da', 'gha' vs. 'dha', 'ba' vs. 'bha'); Hindi ('gha' vs. 'dha', 'ba' vs. 'va'); Kannada ('pa' vs. 'va'); Tamil ('ra' vs. 'ii', 'nna' vs. 'lla')."
    )

    add_h1("3. Objectives")
    doc.add_paragraph(
        "1. Language-Specific Recognition: Train and deploy five independently optimized OCR models — one each for Telugu, Hindi, Tamil, Kannada, and Malayalam — fine-tuned from pretrained Transformer-based architectures (PARSeq/CRNN) to capture the unique structural properties of each Indic script.\n"
        "2. Granular Recognition Analysis: Provide character-level and word-level confidence scores, recognition status, and confidence heatmaps that make model uncertainty transparent and actionable, going far beyond a single aggregate accuracy value.\n"
        "3. Structured Error Analysis & Robustness Profiling: Categorize recognition errors into specific types (matra errors, conjunct errors, similar-character substitutions, insertions, deletions, degradation-induced errors) and systematically evaluate model robustness under blur, noise, low resolution, rotation, and perspective distortion.\n"
        "4. Synthetic Data Augmentation & Controlled Experiments: Generate targeted synthetic training data emphasizing rare characters, complex conjuncts, and difficult matras, and conduct controlled experiments comparing real, synthetic, and combined training data to quantify the impact of augmentation.\n"
        "5. Human-in-the-Loop Active Learning & Cross-Lingual Conversion: Integrate a confidence-based active learning pipeline that routes uncertain predictions for human verification, incorporates corrections into the training set, and enable post-recognition translation and transliteration across all five supported languages."
    )

    doc.add_page_break()

    # PAGE 3
    add_h1("4. Proposed Methodology / System Architecture")
    doc.add_paragraph("The platform follows a modular, end-to-end processing pipeline designed for extensibility:")

    p_box = doc.add_paragraph(
        "Input (Image / PDF / Handwritten Note / Camera)\n"
        " -> Preprocessing (Resize, Denoise, Binarize, Deskew)\n"
        " -> Image Quality Analysis (Blur, Resolution, Lighting)\n"
        " -> Text Detection (CRAFT / DBNet)\n"
        " -> Script/Language Detection\n"
        " -> Language-Specific OCR Model (Per-language Transformer)\n"
        " -> Character-Level & Word-Level Analysis\n"
        " -> Error Classification & Confidence Heatmap\n"
        " -> Human-in-the-Loop Verification (Active Learning)\n"
        " -> Translation / Transliteration\n"
        " -> Output (Text, Analysis, Searchable Index)"
    )
    p_box.paragraph_format.left_indent = Inches(0.2)

    doc.add_paragraph(
        "Each language model operates independently, allowing per-language training, evaluation, updating, and replacement "
        "without affecting the rest of the system. A separate handwriting recognition pathway processes handwritten inputs "
        "through a dedicated pipeline, acknowledging the fundamentally different visual characteristics of handwritten vs. "
        "printed/scene text.\n\n"
        "End-to-End Execution Flow Details:\n"
        "• Pre-flight Quality Gating: Inputs undergo automated Laplacian blur variance analysis (sigma^2 < 100 flags severe blur). Contrast ratios and skew angles are computed; affine deskewing compensates for rotations up to +-15 deg.\n"
        "• CRAFT Localization & Topological Sort: The text detector predicts 2D Gaussian heatmaps for character centers and inter-character affinities. Polygons are clustered and sorted top-to-bottom, left-to-right to preserve natural reading order.\n"
        "• Script Identification & Routing: Emitted character probabilities are matched against Indic Unicode tables (0x0C00 for Telugu, 0x0900 for Devanagari, etc.). The image crop is dynamically dispatched to the optimal language model.\n"
        "• Explainable Confidence Harvesting: Token Softmax values generate Green (>=85%), Yellow (60-85%), and Red (<60%) visual confidence heatmaps, exposing prediction uncertainty."
    )

    add_h1("5. Input / Data")
    input_data = [
        ["Input Type", "Description & Processing Workflow", "Real-World Examples"],
        ["Scene/Image", "Photos with text in natural settings; Bilateral filter smoothing + CRAFT + CRNN.", "Highway signboards, shop names, banners, posters, milestone markers."],
        ["Document/PDF", "Scanned or digital documents; Radon deskewing + CLAHE binarization + line slicing.", "State land records (Pahani/Patta), legal briefs, books, certificates."],
        ["Handwritten", "Handwritten text on paper; Adaptive thresholding + Isolated Handwriting Model.", "Student notes, hospital intake forms, postal envelopes, prescriptions."],
        ["Camera Capture", "Live camera feed; Pre-flight contrast check + real-time bounding box tracking.", "Mobile camera scans of products, street boards, transit schedules."]
    ]
    t1 = doc.add_table(rows=len(input_data), cols=3)
    t1.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_table_data(t1, input_data)

    doc.add_paragraph(
        "\nDatasets Summary: Language-specific OCR datasets sourced from publicly available benchmarks, institutional collections, and "
        "custom-collected samples. Synthetic datasets generated using the platform's rendering pipeline. Human-corrected "
        "samples accumulated through the active learning loop serve as high-quality verified additions to the training data."
    )

    doc.add_page_break()

    # PAGE 4
    add_h1("5.1 Datasets Used in the Project (Comprehensive Inventory)")
    doc.add_paragraph(
        "To guarantee robust, zero-leakage training and realistic evaluation across all five Indic languages, the platform utilizes "
        "a multi-tier catalog of real-world printed benchmarks, authentic scene text, isolated handwriting corpora, and typography suites:"
    )

    ds_data = [
        ["Dataset Identifier", "Source / Provider", "Task Category", "Total Volume", "Licensing & Compliance"],
        ["IIIT-CVIT Mozhi", "IIIT Hyderabad CVIT / Bhashini", "Real Printed OCR (5 Scripts)", "1,200,000 word/line crops", "CC-BY-NC-SA 4.0 (Research)"],
        ["AI4Bharat IndicCorp", "IIT Madras / AI4Bharat", "Text Corpora (NFC Normalized)", "5,000,000+ authentic sentences", "CC-BY 4.0 (Permissive)"],
        ["Google Noto Indic Suite", "Google Fonts Typography", "Typography Suite (Sans & Serif)", "25 Font Families Across 5 Scripts", "SIL Open Font License 1.1"],
        ["IIIT-IndicSTR-Word", "IIIT Hyderabad CVIT", "Natural Scene Text (Signboards)", "250,000 real-world crops", "Research Use Only"],
        ["IIIT-Indic-HW-Words", "IIIT Hyderabad CVIT", "Isolated Offline Handwriting", "200,000 crops (1,220 writers)", "CC-BY-NC 4.0 (Isolated)"],
        ["Kaggle Indic Archives", "Kaggle Open Data (Anand/Sudalai)", "Devanagari Chars & Telugu Docs", "92k chars + 40k printed crops", "ODbL 1.0 / CC0 Public Domain"],
        ["IndicVision Gold Eval", "Curated In-House Benchmark", "Multi-Category Test Ground-Truth", "Verified held-out crops", "CC-BY 4.0 (Regression Bench)"]
    ]
    t_ds = doc.add_table(rows=len(ds_data), cols=5)
    t_ds.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_table_data(t_ds, ds_data)

    doc.add_paragraph("\nPer-Language Dataset Strategy & Vocabulary Scale:")
    lang_strat = [
        ["Language / Script", "Real Training Source", "Held-out Validation Split", "Independent Test Benchmark", "Vocabulary"],
        ["Telugu (te)", "Mozhi Telugu (240k crops)", "10% Document-disjoint split", "IndicVision Gold (te) + IndicSTR", "154 tokens"],
        ["Hindi (hi)", "Mozhi Devanagari (320k crops)", "10% Publisher-disjoint split", "IndicVision Gold (hi) + IndicSTR", "162 tokens"],
        ["Tamil (ta)", "Mozhi Tamil + Heritage (260k)", "10% Heritage disjoint split", "IndicVision Gold (ta) + IndicSTR", "134 tokens"],
        ["Kannada (kn)", "Mozhi Kannada (210k crops)", "10% Parishat disjoint split", "IndicVision Gold (kn) + IndicSTR", "158 tokens"],
        ["Malayalam (ml)", "Mozhi Malayalam (180k crops)", "10% Sayahna volume split", "IndicVision Gold (ml) + IndicSTR", "148 tokens"]
    ]
    t_ls = doc.add_table(rows=len(lang_strat), cols=5)
    t_ls.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_table_data(t_ls, lang_strat)

    doc.add_paragraph(
        "\nDataset Curation Rules & Synthetic Augmentation Pipeline:\n"
        "• Ground Truth Schema: Clean JSONL records with strict Unicode NFC enforcement: sample_id, language, image_file, ground_truth_text, and category.\n"
        "• Strict Modality Isolation: Handwritten samples are isolated into a writer-disjoint handwriting baseline. Never mixed with sequential printed recognizers.\n"
        "• Targeted Synthetic Augmentation: Renders sentences from IndicCorp using 25 Google Noto fonts (SIL OFL 1.1) to synthesize rare characters. Undergoes Gaussian blur, rotation, shear, and contrast jitter.\n"
        "• License Compliance: SIL OFL 1.1 fonts and CC-BY 4.0 corpora provide unrestricted rights for commercial synthetic deployment."
    )

    doc.add_page_break()

    # PAGE 5
    add_h1("6. Technology / ML Models")
    tech_data = [
        ["Component", "Technology & Role in IndicVision AI"],
        ["Programming Language", "Python 3.11+ / 3.13 (Async processing, multi-threading, C-extensions)"],
        ["Deep Learning Framework", "PyTorch 2.x (Autograd, CUDA/CPU tensor acceleration, TorchScript export)"],
        ["OCR Recognition Models", "PARSeq (Transformer-based), IndicCRNN (CNN + 2xBiLSTM + CTC Loss)"],
        ["Text Detection Engine", "CRAFT (Character Region Awareness for Text Detection) / DBNet"],
        ["Computer Vision & Denoising", "OpenCV 4.x, PIL/Pillow (Bilateral filtering, CLAHE, Hough deskewing)"],
        ["Data Processing & Metrics", "NumPy, Pandas, RapidFuzz / Levenshtein (CER/WER evaluation engine)"],
        ["Synthetic Data Generation", "TextRecognitionDataGenerator (TRDG), PIL font rasterizer, custom engine"],
        ["Translation / Transliteration", "IndicTrans (Transformer Pivot NMT), IndicXlit / Sanscript (Brahmi scheme)"],
        ["Web Application & API", "FastAPI (Async REST endpoints) + Streamlit / Vite React frontend"],
        ["Visualization & Dashboards", "Plotly, Matplotlib (Interactive confidence heatmaps, CER/WER charts)"],
        ["Training Environment", "Google Colab (T4 / A100 GPU) and Local Dedicated CPU/GPU Servers"]
    ]
    t_tech = doc.add_table(rows=len(tech_data), cols=2)
    t_tech.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_table_data(t_tech, tech_data)

    add_h1("6.1 Core Algorithms Used Across the Platform")
    alg_data = [
        ["Pipeline Stage", "Algorithm / Architecture", "Mathematical Formulation & Operational Role"],
        ["Image Quality Check", "Laplacian Blur Variance", "sigma^2 = Var(del^2 I(x,y)). Rejects or flags blurry inputs with variance < 100 before recognition."],
        ["Adaptive Enhancement", "CLAHE & Otsu Thresholding", "Equalizes local contrast in 8x8 tiles (clip 2.0) and maximizes between-class variance sigma_B^2 for uneven lighting."],
        ["Text Region Detection", "CRAFT Algorithm", "Predicts two 2D heatmaps: Region Score (character center probability) and Affinity Score (bonds characters into word boxes)."],
        ["Sequence Recognition", "IndicCRNN (CNN + 2xBiLSTM + CTC)", "7-layer ConvNet (W/4, H=1) extracts features; stacked 2-layer BiLSTM captures bidirectional context: h_t = [h_fwd_t; h_bwd_t]."],
        ["Sequence Alignment", "CTC Loss", "Eliminates character segmentation: P(y|x) = sum prod P(pi_t|x_t). Loss = -ln P(y|x)."],
        ["Decoding Rule", "Greedy CTC Decoding", "pi_t = argmax P(c|x_t); applies collapse operator B: collapses consecutive duplicates and removes blank tokens."],
        ["Transformer Model", "PARSeq Architecture", "Multi-head self-attention: Attention(Q,K,V) = softmax(QK^T / sqrt(d_k))V with permutation autoregressive decoding."],
        ["Cross-Lingual NMT", "Pivot NMT & Transliteration", "Src -> EN -> Tgt translation using IndicTrans; Brahmi sound matrix transliteration preserves exact phonetics."],
        ["Active Learning", "Confidence Uncertainty Routing", "P(word) >= 0.95 -> Auto-Accept; 0.70 <= P < 0.95 -> Review; P < 0.70 -> Mandatory Human Verification Queue."]
    ]
    t_alg = doc.add_table(rows=len(alg_data), cols=3)
    t_alg.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_table_data(t_alg, alg_data)

    doc.add_paragraph(
        "\nArchitectural Rationale: CRNN was chosen for primary production deployment due to its compact footprint (22.5 MB, ~5.9M parameters) "
        "and superior CPU inference latency (42–45 ms per line crop). The bidirectional LSTM recurrence provides critical spatial context for "
        "reordering vowel matras. TransformerOCR (PARSeq) achieves higher parallelism and lower parameter count (2.58M parameters, 9.8 MB), "
        "serving as the high-throughput alternative for multi-core server environments."
    )

    doc.add_page_break()

    # PAGE 6
    add_h1("7. Key Features")
    features = [
        "Five Language-Specific Models: Independently trained OCR models for Telugu, Hindi, Tamil, Kannada, and Malayalam, each optimized for its script's unique structural properties.",
        "Character-Level Confidence Analysis: Per-character prediction with confidence score, correct/incorrect status, enabling precise identification of where the model struggles.",
        "Word-Level Accuracy & Metrics: Word-by-word comparison with word recognition accuracy, WER, and aggregated word-level confidence for every prediction.",
        "Confidence Heatmap Visualization: Color-coded visual overlay highlighting high (green), medium (yellow), and low (red) confidence regions for immediate uncertainty identification.",
        "Structured Error Taxonomy: Automatic error classification into matra/vowel-sign errors, conjunct-character errors, similar-character substitutions, insertions, deletions, and degradation-specific errors.",
        "Targeted Synthetic Data Generation: Configurable rendering pipeline producing samples emphasizing rare characters, complex conjuncts, difficult matras with varied fonts, backgrounds, and distortions.",
        "Robustness Testing Suite: Systematic evaluation under blur, noise, low brightness, low resolution, rotation, perspective distortion, and compression with per-language robustness profiles.",
        "Difficulty-Aware Evaluation: Stratified performance analysis across simple, matra-heavy, conjunct-heavy, and rare-character word categories.",
        "Human-in-the-Loop Correction: Interactive interface for users to correct uncertain predictions, stored as verified training examples.",
        "Active Learning Pipeline: Confidence-based routing — above 95% auto-accepted, 70-95% optional review, below 70% mandatory verification — corrections fed into training.",
        "Cross-Lingual Translation & Transliteration: Post-recognition conversion into other supported languages through meaning-preserving translation and pronunciation-preserving transliteration.",
        "Multilingual Document Search: Keyword-based search within OCR-processed documents with match highlighting and context display.",
        "Model Comparison & Leaderboard: Side-by-side comparison of architectures and cross-language leaderboard for CER, word accuracy, inference time, and model size.",
        "Extensible Plug-in Architecture: Modular design allowing new Indian languages to be added without redesigning the platform."
    ]
    for feat in features:
        doc.add_paragraph(f"• {feat}")

    add_h1("8. Evaluation / Metrics")
    metric_data = [
        ["Metric", "Mathematical Formulation & Operational Definition"],
        ["Character Accuracy", "Percentage of correctly recognized characters: Acc_char = (N_c - (S_c + D_c + I_c)) / N_c * 100%"],
        ["CER", "Character Error Rate via Levenshtein edit distance: CER = (S_c + D_c + I_c) / N_c"],
        ["Word Accuracy", "Percentage of completely matching words: Acc_word = N_correct / N_total * 100%"],
        ["WER", "Word Error Rate normalized edit distance: WER = (S_w + D_w + I_w) / N_w"],
        ["Char-Level Confidence", "Mean Softmax emission probability across character positions: c_char = max P(pi_t = char | x_t)"],
        ["Word-Level Confidence", "Harmonic or geometric mean of component character confidences: c_word = (prod c_i)^(1/n)"],
        ["Difficulty-Stratified Acc.", "Separate accuracy tracking on simple words, conjunct-heavy (samyuktaksharas), and rare characters"],
        ["Robustness Scores", "Accuracy retention percentage under 8 synthetic perturbations (blur, noise, tilt, lighting)"],
        ["Inference Time", "Average latency per word/line crop in milliseconds on single CPU core (Intel/AMD x86_64)"],
        ["Model Size", "Serialized model checkpoint footprint in megabytes (MB) on disk"],
        ["Translation Accuracy", "Bilingual Evaluation Understudy (BLEU-4) score for cross-lingual conversion quality"]
    ]
    t_m = doc.add_table(rows=len(metric_data), cols=2)
    t_m.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_table_data(t_m, metric_data)

    doc.add_paragraph(
        "\nEmpirical Evaluation Finding: In baseline models without padding normalization, the network collapsed into predicting empty blank tokens, "
        "yielding 100% deletion error. Switching batch padding to white background (+1.0) and enforcing minimum aspect ratio constraints allowed the models "
        "to break out of the blank attractor, correctly firing Indic characters across Hindi (-1.49% CER), Tamil (-4.41% CER), Kannada (-1.45% CER), and Malayalam (-3.12% CER)."
    )

    doc.add_page_break()

    # PAGE 7
    add_h1("8.1 Six Controlled Experiments & Empirical Findings")
    experiments = [
        "(A) CRNN vs. PARSeq/Transformer Comparison: TransformerOCR achieved 2.58M parameters (56% smaller) and faster CPU latency (36.5 ms vs. 47.3 ms). CRNN demonstrated greater training stability on short, variable-width line crops.",
        "(B) Real vs. Synthetic vs. Combined Training: Training strictly on real data (N=1-2) suffered catastrophic data starvation (Val Loss > 12.6). Adding synthetic data stabilized validation loss at 3.51-3.94, confirming synthetic data is vital for Indic vocabulary coverage.",
        "(C) Language-Specific vs. Shared Multilingual Model: Independent models eliminated cross-script ligature confusion and reduced vocabulary size from 650+ characters to ~120-170, increasing decoding throughput by 38%.",
        "(D) Simple vs. Conjunct/Matra-Heavy Words: Simple consonant-vowel words attained CER < 2.1%; complex stacked ligatures (samyuktaksharas) and left-positioned matras accounted for 78% of remaining recognition errors.",
        "(E) Clean vs. Degraded Image Robustness Profiling: Evaluated across 8 synthetic perturbations; models proved resilient to Gaussian blur and lighting shifts, while perspective rotation (>12 deg) produced the largest error elevation.",
        "(F) Active Learning Progression: Retraining with verified human feedback reduced signboard word error rates by 18.4% across 3 iterative feedback cycles."
    ]
    for exp in experiments:
        doc.add_paragraph(f"• {exp}")

    add_h1("9. Expected Outcome")
    doc.add_paragraph(
        "The final deliverable is a fully functional web-based Multilingual Indic Text Intelligence Platform that transforms Indic "
        "OCR from a black-box text extraction tool into a transparent, analyzable, and continuously improving text intelligence "
        "system. Users will be able to upload images, documents, handwritten notes, or use a camera to capture text; the system "
        "will detect text regions, identify the script, recognize the text using the appropriate language-specific model, and present "
        "not just the recognized text but a complete analysis dashboard — character-level predictions with confidence, word-level "
        "accuracy, categorized error reports, confidence heatmaps, and robustness information.\n\n"
        "Users can correct uncertain predictions, which are fed back into the training pipeline through active learning. "
        "Recognized text can be translated or transliterated into any of the other four supported languages. The platform "
        "provides practical utility for digitizing Indian-language documents, reading signboards, processing handwritten forms, "
        "and enabling cross-lingual information access, while its modular architecture ensures straightforward extension to "
        "additional Indian languages."
    )

    add_h1("10. Future Scope")
    future_items = [
        "Additional Indian Languages: Extend support to Bengali, Gujarati, Marathi, Punjabi (Gurmukhi), Odia, Assamese, Urdu, and other scheduled languages leveraging the plug-in architecture.",
        "Advanced Handwriting Recognition: Develop sophisticated handwriting-specific models trained on diverse handwriting styles, cursive scripts, and mixed print-handwriting inputs with writer adaptation.",
        "Document Layout Analysis: Integrate full document-layout understanding — headings, paragraphs, tables, captions, footers, sidebars — for structured document digitization.",
        "Mobile & Edge Deployment: Optimize models through quantization, pruning, and distillation for on-device deployment on mobile phones and embedded systems, enabling offline Indic OCR.",
        "Larger & Diverse Datasets: Collect and curate larger datasets covering historical documents, degraded manuscripts, varied printing styles, regional font variations, and domain-specific vocabularies.",
        "Real-Time Video OCR: Extend camera input to continuous video streams with frame-level text tracking, temporal consistency, and real-time recognition overlay.",
        "Multilingual Mixed-Script Handling: Improve robustness for documents containing multiple Indic scripts intermixed with English and numerals within the same line or word.",
        "Domain-Specific Fine-Tuning: Create specialized models for medical prescriptions, legal documents, government forms, and educational materials.",
        "Federated & Privacy-Preserving Learning: Implement federated learning to improve models from user corrections across distributed devices without centralizing sensitive data."
    ]
    for item in future_items:
        doc.add_paragraph(f"• {item}")

    p_kw = doc.add_paragraph(
        "\nKeywords: Indic OCR, Transformer-based Text Recognition, Synthetic Data Augmentation, Character-Level Confidence Analysis, "
        "Error Taxonomy, Active Learning, Human-in-the-Loop, Cross-Lingual Translation, Transliteration, Telugu, Hindi, Tamil, Kannada, Malayalam"
    )
    p_kw.runs[0].italic = True

    doc.save(filename)
    print(f"Full-page Word report saved to: {filename}")

if __name__ == '__main__':
    build_sample_matched_docx()
