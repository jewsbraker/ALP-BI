"""
Generator Presentasi Mentoring / ALP (3 Slide — 1 Slide per Anggota)
Topik 4A: Ketahanan & Produksi Padi Nasional Indonesia (2021–2025)
Stakeholder A: Kepala Ketersediaan Pangan — Badan Pangan Nasional (Bapanas)

Cara menjalankan:
    pip install python-pptx
    python generate_mentoring_ppt.py

Output:
    Mentoring_BI_Topic4A_3Slides.pptx (di folder project yang sama)
"""

from pathlib import Path
import sys

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.enum.shapes import MSO_SHAPE
except ImportError:
    print("[ERROR] Library 'python-pptx' belum terpasang.")
    print("Jalankan perintah berikut terlebih dahulu:")
    print("    pip install python-pptx")
    sys.exit(1)


# ==============================================================================
# KONFIGURASI PALET WARNA & LAYOUT (16:9 WIDESCREEN)
# ==============================================================================
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
OUTPUT_FILE = BASE_DIR / "Mentoring_BI_Topic4A_3Slides.pptx"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# Palet Warna: Agricultural Executive BI
C_PRIMARY = RGBColor(0x1B, 0x43, 0x32)      # Deep Forest Green
C_SECONDARY = RGBColor(0x2D, 0x6A, 0x4F)    # Rich Emerald
C_ACCENT = RGBColor(0xD4, 0xA0, 0x17)       # Harvest Gold
C_ACCENT_SOFT = RGBColor(0xFD, 0xF6, 0xE3)  # Soft Gold Tint
C_BG = RGBColor(0xF4, 0xF7, 0xF5)           # Soft Sage Off-White
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xD8, 0xE2, 0xDC)       # Subtle Card Border
C_TEXT = RGBColor(0x1F, 0x29, 0x33)         # Dark Slate
C_MUTED = RGBColor(0x52, 0x60, 0x6D)        # Muted Gray
C_ALERT = RGBColor(0xC0, 0x39, 0x2B)        # Deficit / Warning Coral
C_ALERT_SOFT = RGBColor(0xFD, 0xED, 0xEC)   # Soft Red Tint
C_MINT_SOFT = RGBColor(0xE8, 0xF5, 0xEE)    # Soft Green Tint

FONT_NAME = "Calibri"


# ==============================================================================
# FUNGSI HELPER VISUAL
# ==============================================================================
def set_slide_bg(slide, color=C_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color, border_color=None,
             border_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    if rounded and hasattr(shape, "adjustments") and len(shape.adjustments) > 0:
        shape.adjustments[0] = 0.05
    return shape


def add_textbox(slide, left, top, width, height, text="", font_size=11,
                bold=False, color=C_TEXT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        run = p.add_run()
        run.text = text
        run.font.name = FONT_NAME
        run.font.size = Pt(font_size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb


def add_header_footer(slide, member_badge, title, subtitle, slide_num):
    # Top Banner
    add_rect(slide, Inches(0), Inches(0), SLIDE_W, Inches(1.02), C_PRIMARY)
    # Gold Accent Line
    add_rect(slide, Inches(0), Inches(1.02), SLIDE_W, Inches(0.05), C_ACCENT)

    # Member Badge (top right)
    badge = add_rect(slide, Inches(10.85), Inches(0.22), Inches(2.15), Inches(0.42),
                     C_ACCENT, rounded=True)
    tf = badge.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = member_badge
    r.font.name = FONT_NAME
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = C_PRIMARY

    # Title & Subtitle
    add_textbox(slide, Inches(0.45), Inches(0.12), Inches(10.2), Inches(0.48),
                title, font_size=21, bold=True, color=C_WHITE)
    add_textbox(slide, Inches(0.45), Inches(0.58), Inches(10.2), Inches(0.35),
                subtitle, font_size=11.5, bold=False, color=RGBColor(0xD8, 0xF3, 0xDC))

    # Footer bar
    add_rect(slide, Inches(0), Inches(7.16), SLIDE_W, Inches(0.34), C_WHITE,
             border_color=C_BORDER, border_pt=0.75)
    add_textbox(
        slide, Inches(0.45), Inches(7.19), Inches(10.8), Inches(0.26),
        "AFL-3 & ALP Business Intelligence  |  Topik 4A: Food & Agriculture (Badan Pangan Nasional)  |  Source: BPS, accessed 7 Dec 2026",
        font_size=8.5, color=C_MUTED
    )
    add_textbox(
        slide, Inches(11.8), Inches(7.19), Inches(1.1), Inches(0.26),
        f"Slide {slide_num} / 3", font_size=8.5, bold=True, color=C_PRIMARY,
        align=PP_ALIGN.RIGHT
    )


def add_kpi_card(slide, left, top, width, height, value, label, sublabel,
                 accent_color=C_SECONDARY):
    add_rect(slide, left, top, width, height, C_WHITE, border_color=C_BORDER,
             border_pt=1.0, rounded=True)
    # Left color strip
    add_rect(slide, left, top + Inches(0.1), Inches(0.08), height - Inches(0.2),
             accent_color)
    add_textbox(slide, left + Inches(0.18), top + Inches(0.06),
                width - Inches(0.24), Inches(0.38),
                value, font_size=19, bold=True, color=C_PRIMARY)
    add_textbox(slide, left + Inches(0.18), top + Inches(0.44),
                width - Inches(0.24), Inches(0.24),
                label, font_size=10, bold=True, color=C_TEXT)
    add_textbox(slide, left + Inches(0.18), top + Inches(0.67),
                width - Inches(0.24), Inches(0.24),
                sublabel, font_size=8.5, color=C_MUTED)


def add_card_header(slide, left, top, width, title, bg_color=C_SECONDARY):
    bar = add_rect(slide, left, top, width, Inches(0.34), bg_color)
    tf = bar.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.12)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = FONT_NAME
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = C_WHITE


def add_bullets(slide, left, top, width, height, items, font_size=10,
                space_after=5):
    """
    items: list of tuples (bold_prefix, regular_text)
    """
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)

    for idx, (prefix, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.12

        r_dot = p.add_run()
        r_dot.text = "▪ "
        r_dot.font.name = FONT_NAME
        r_dot.font.size = Pt(font_size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = C_SECONDARY

        if prefix:
            r_pre = p.add_run()
            r_pre.text = prefix
            r_pre.font.name = FONT_NAME
            r_pre.font.size = Pt(font_size)
            r_pre.font.bold = True
            r_pre.font.color.rgb = C_TEXT

        r_body = p.add_run()
        r_body.text = body
        r_body.font.name = FONT_NAME
        r_body.font.size = Pt(font_size)
        r_body.font.color.rgb = C_TEXT


def style_table(table, col_widths, headers, rows, font_size=8.8):
    for i, w in enumerate(col_widths):
        table.columns[i].width = w

    # Header row
    for c_idx, h_text in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_PRIMARY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h_text
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    # Data rows
    for r_idx, row_vals in enumerate(rows, start=1):
        bg = C_WHITE if r_idx % 2 == 1 else C_BG
        for c_idx, val in enumerate(row_vals):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            r.font.bold = (c_idx == 0)
            r.font.color.rgb = C_TEXT


# ==============================================================================
# SLIDE 1 — ANGGOTA 1: KONTEKS STAKEHOLDER, PIPELINE & DATA CLEANING
# ==============================================================================
def build_slide_1(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_header_footer(
        slide,
        "ANGGOTA 1  |  DATA & PREP",
        "Konteks Bisnis, Arsitektur Dataset & Penanganan Masalah Data",
        "Stakeholder A: Kepala Ketersediaan Pangan — Badan Pangan Nasional (Bapanas) | Rencana Distribusi Beras 2027",
        slide_num=1,
    )

    # KPI Strip (4 cards)
    kpis = [
        ("182 × 22", "Merged Flat Table", "Grain: kode_prov × tahun | 0 duplikat", C_PRIMARY),
        ("2021–2025", "5 Tahun Data BPS", "34 prov (21–22) → 38 prov (23–25)", C_SECONDARY),
        ("6 / 6 Match", "Trace Check Valid", "100% cocok dari sel mentah BPS", C_ACCENT),
        ("0,00007%", "Max Gap Nasional", "Cross-check sum prov vs baris Indonesia", C_SECONDARY),
    ]
    start_x = Inches(0.45)
    card_w = Inches(2.96)
    gap = Inches(0.20)
    for i, (val, lbl, sub, col) in enumerate(kpis):
        add_kpi_card(slide, start_x + i * (card_w + gap), Inches(1.22),
                     card_w, Inches(0.95), val, lbl, sub, col)

    # LEFT CARD: Masalah Data & Keputusan Cleaning (19 Langkah)
    left_x, left_y, left_w, left_h = Inches(0.45), Inches(2.32), Inches(6.55), Inches(4.68)
    add_rect(slide, left_x, left_y, left_w, left_h, C_WHITE, border_color=C_BORDER)
    add_card_header(slide, left_x, left_y, left_w,
                    "Masalah Data BPS & Keputusan Cleaning (19 Langkah Reproducible)", C_PRIMARY)

    cleaning_items = [
        ("Format Angka & Missing Markers: ",
         "Konversi format Indonesia ('1.234,56' → 1234.56); 32 sel kosong (12 '–' padi & 20 '...' penduduk) diubah ke NaN/kosong (bukan 0)."),
        ("Cegah Double-Counting: ",
         "10 baris total 'Indonesia' dipisah dari tabel provinsi dan hanya dipakai untuk validasi silang (National_Check)."),
        ("Pemekaran 4 Provinsi Papua (2022–2023): ",
         "4 baris 2022 tanpa data dihapus; dibuat kolom status_wilayah, prov_komparabel, & per_kapita_valid agar tren 2021–2025 tetap apple-to-apple tanpa mengubah angka asli BPS."),
        ("Standardisasi Satuan & Master Key: ",
         "Penduduk dikonversi dari ribu ke jiwa (×1.000); join penuh pada kode_prov dengan 00_Master_Provinsi (koordinat lat/lon untuk peta Papua baru)."),
        ("Keputusan Analitis (Rate & Scope): ",
         "Rasio (produktivitas, per kapita, pangsa) tidak disimpan statis melainkan dihitung tertimbang (SUM/SUM) di Tableau. Tabel NTP dikecualikan (khusus Stakeholder B)."),
        ("Kategori Turunan: ",
         "kelas_produksi (Major ≥3 jt t, Medium, Small) & kelas_per_kapita (High ≥250, Medium 100–249, Low <100 kg/jiwa) sebagai proksi pasokan."),
    ]
    add_bullets(slide, left_x + Inches(0.12), left_y + Inches(0.42),
                left_w - Inches(0.24), left_h - Inches(0.50),
                cleaning_items, font_size=9.8, space_after=6)

    # RIGHT TOP CARD: Stakeholder & 4 Pertanyaan Bisnis
    right_x, right_y, right_w = Inches(7.18), Inches(2.32), Inches(5.70)
    top_h = Inches(1.88)
    add_rect(slide, right_x, right_y, right_w, top_h, C_MINT_SOFT, border_color=C_SECONDARY)
    add_card_header(slide, right_x, right_y, right_w,
                    "Keputusan Stakeholder A (Bapanas) & 4 Pertanyaan Utama", C_SECONDARY)
    stake_items = [
        ("Q1 Konsentrasi: ", "Provinsi produsen padi terbesar & tingkat konsentrasi pasokan nasional."),
        ("Q2 Defisit Lokal: ", "Provinsi berproduksi per kapita rendah & tren ketergantungan 2021–2025."),
        ("Q3 Sumber Tumbuh: ", "Pertumbuhan produsen utama didorong perluasan panen atau produktivitas?"),
        ("Q4 Volatilitas: ", "Provinsi dengan ayunan (swing) produksi YoY terbesar & waktu kejadiannya."),
    ]
    add_bullets(slide, right_x + Inches(0.10), right_y + Inches(0.40),
                right_w - Inches(0.20), top_h - Inches(0.44),
                stake_items, font_size=9.5, space_after=4)

    # RIGHT BOTTOM CARD: Ringkasan Sumber & Deliverables Data
    bot_y, bot_h = Inches(4.35), Inches(2.65)
    add_rect(slide, right_x, bot_y, right_w, bot_h, C_WHITE, border_color=C_BORDER)
    add_card_header(slide, right_x, bot_y, right_w,
                    "Sumber Data BPS & Artefak Dokumentasi Siap Mentoring", C_PRIMARY)

    tbl_shape = slide.shapes.add_table(
        5, 3, right_x + Inches(0.12), bot_y + Inches(0.44),
        right_w - Inches(0.24), Inches(2.08)
    )
    style_table(
        tbl_shape.table,
        [Inches(1.65), Inches(2.15), Inches(1.66)],
        ["Komponen / File", "Isi Utama", "Status Validasi"],
        [
            ["merged_dataset_padi.csv", "182 baris × 22 kolom (Padi + Penduduk + Master)", "0 duplikat, siap Tableau"],
            ["..._documentation.xlsx", "5 sheet: Data, Dict, Cleaning_Log, Trace, Nat_Check", "Lengkap & terdokumentasi"],
            ["AFL3_Topic4A_...ipynb", "Pipeline Python ETL, EDA, & validasi otomatis", "Reproducible 100%"],
            ["Trace Check (6 Sampel)", "Jatim '25, Aceh '21, Papua Sel '23, Jabar '25, dll.", "6/6 Cocok (Match = Yes)"],
        ],
        font_size=8.6,
    )


# ==============================================================================
# SLIDE 2 — ANGGOTA 2: TEMUAN KUANTITATIF Q1–Q4 & VISUALISASI
# ==============================================================================
def build_slide_2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_header_footer(
        slide,
        "ANGGOTA 2  |  ANALISIS Q1–Q4",
        "Temuan Utama: Produksi Nasional Naik +13,3%, namun Risiko Konsentrasi & Defisit Tinggi",
        "Ringkasan hasil analisis kuantitatif 2021–2025 untuk menjawab seluruh pertanyaan Kepala Ketersediaan Pangan",
        slide_num=2,
    )

    # KPI Strip (4 cards)
    kpis = [
        ("60,21 Jt Ton", "Produksi Padi 2025", "+13,29% YoY | Produktivitas 53,18 ku/ha", C_PRIMARY),
        ("64,88%", "Pangsa Top 5 Provinsi", "Jatim, Jabar, Jateng, Sulsel, Sumsel (2025)", C_ACCENT),
        ("12 Wilayah", "Defisit (<100 kg/jiwa)", "DKI 0,14 kg, Kepri 0,31 kg, Papua Brt 11,6 kg", C_ALERT),
        ("8 dari 10", "Tumbuh via Luas Panen", "Ekspansi lahan dominan (71–103% kontribusi)", C_SECONDARY),
    ]
    start_x = Inches(0.45)
    card_w = Inches(2.96)
    gap = Inches(0.20)
    for i, (val, lbl, sub, col) in enumerate(kpis):
        add_kpi_card(slide, start_x + i * (card_w + gap), Inches(1.22),
                     card_w, Inches(0.95), val, lbl, sub, col)

    # LEFT COLUMN: 4 Finding Cards (Q1, Q2, Q3, Q4)
    col_x = Inches(0.45)
    col_w = Inches(6.50)
    card_h = Inches(1.09)
    v_gap = Inches(0.11)
    y0 = Inches(2.32)

    findings = [
        ("Q1 — Konsentrasi Produksi Sangat Tinggi di Jawa",
         "Top 5 produsen 2025 (Jatim 10,44 jt t, Jabar 10,23 jt t, Jateng 9,30 jt t, Sulsel 5,47 jt t, Sumsel 3,63 jt t) menguasai 64,88% produksi nasional. Sepanjang 2021–2025, Pulau Jawa menyumbang 55,19% total padi.",
         C_PRIMARY),
        ("Q2 — Wilayah Defisit Lokal Makin Bergantung",
         "12 wilayah komparabel berada di bawah 100 kg/jiwa (2025). Ketergantungan memburuk di DKI Jakarta (-54,5% → 0,14 kg), Papua Barat* (-50,2% → 11,6 kg), Maluku Utara (-23,7% → 16,5 kg), & Maluku (-16,0% → 52,7 kg).",
         C_ALERT),
        ("Q3 — Pertumbuhan Didominasi Luas Panen, Bukan Yield",
         "Pada 8 dari 10 produsen utama (2021–2025), 71–103% pertumbuhan berasal dari perluasan panen (mis. Sumsel +42,1%, Sumut +37,3%, Lampung +30,9%). Kontrasnya, Jawa Tengah (-3,3%) & Aceh (-1,2%) justru kontraksi.",
         C_SECONDARY),
        ("Q4 — Ayunan (Swing) YoY Tajam pada Tahun 2025",
         "Swing persentase terbesar terjadi di Papua* (+61,3% di 2025; -32,3% di 2022), NTT (+36,8%), Papua Barat* (-34,6%), & Malut (-27,5%). Secara tonase absolut, lonjakan terbesar di Jabar (+1,60 jt t) & Sumsel (+0,72 jt t).",
         C_ACCENT),
    ]

    for idx, (ftitle, fbody, fcol) in enumerate(findings):
        cy = y0 + idx * (card_h + v_gap)
        add_rect(slide, col_x, cy, col_w, card_h, C_WHITE, border_color=C_BORDER, rounded=True)
        add_rect(slide, col_x, cy + Inches(0.08), Inches(0.10), card_h - Inches(0.16), fcol)
        add_textbox(slide, col_x + Inches(0.20), cy + Inches(0.06),
                    col_w - Inches(0.28), Inches(0.28),
                    ftitle, font_size=10.5, bold=True, color=fcol)
        add_textbox(slide, col_x + Inches(0.20), cy + Inches(0.34),
                    col_w - Inches(0.28), Inches(0.70),
                    fbody, font_size=9.2, color=C_TEXT)

    # RIGHT COLUMN: Embedded Charts (chart_03.png & chart_04.png)
    rx = Inches(7.15)
    rw = Inches(5.73)
    chart_slots = [
        (Inches(2.32), Inches(2.28), ASSETS_DIR / "chart_03.png",
         "Visual Q1: Pareto Top 15 Produsen Padi (2025)"),
        (Inches(4.72), Inches(2.28), ASSETS_DIR / "chart_04.png",
         "Visual Q2: Per Kapita 2021 vs 2025 Wilayah Defisit"),
    ]
    for cy, ch, img_path, caption in chart_slots:
        add_rect(slide, rx, cy, rw, ch, C_WHITE, border_color=C_BORDER)
        add_card_header(slide, rx, cy, rw, caption, C_SECONDARY)
        if img_path.exists():
            slide.shapes.add_picture(
                str(img_path), rx + Inches(0.12), cy + Inches(0.38),
                width=rw - Inches(0.24), height=ch - Inches(0.44)
            )
        else:
            add_textbox(
                slide, rx + Inches(0.2), cy + Inches(0.95), rw - Inches(0.4), Inches(0.6),
                f"[Grafik {img_path.name} tidak ditemukan di folder assets/]",
                font_size=9.5, color=C_MUTED, align=PP_ALIGN.CENTER
            )


# ==============================================================================
# SLIDE 3 — ANGGOTA 3: TABLEAU, REKOMENDASI 2027 & POIN MENTORING
# ==============================================================================
def build_slide_3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_header_footer(
        slide,
        "ANGGOTA 3  |  TABLEAU & STRATEGI",
        "Progres Dashboard Tableau, Rekomendasi Bapanas 2027 & Poin Diskusi Mentoring",
        "Big Idea: Amankan koridor distribusi wilayah defisit & perluas sentra luar Jawa berbasis produktivitas serta buffer volatilitas",
        slide_num=3,
    )

    # LEFT COLUMN: Progres Tableau & Checklist Final
    lx, ly, lw, lh = Inches(0.45), Inches(1.25), Inches(5.85), Inches(5.75)
    add_rect(slide, lx, ly, lw, lh, C_WHITE, border_color=C_BORDER)
    add_card_header(slide, lx, ly, lw,
                    "Progres Tableau (ALP BUSINESS INTELLIGENCE.twb)", C_PRIMARY)

    tab_items = [
        ("11 Worksheet Lengkap (Q1–Q11): ",
         "Tren nasional, kontribusi pulau, peta provinsi (lat/lon master), per kapita, Top N, treemap, scatter, box plot, YoY swing, & dekomposisi luas vs produktivitas."),
        ("Dashboard & Story Interaktif: ",
         "Sudah memiliki Executive Dashboard, Dashboard Dinamika & Analisis Lanjutan, serta Tableau Story (6 story points) dengan Dashboard Actions."),
        ("Fitur Teknis Rubrik Terpenuhi: ",
         "13 Calculated Fields (agregasi rasio tertimbang SUM/SUM), LOD {FIXED [tahun]}, Table Calc (LOOKUP YoY), 2 Parameter (Top N & Ambang per Kapita), Context Filter, & Set (Top 5 Produsen)."),
    ]
    add_bullets(slide, lx + Inches(0.12), ly + Inches(0.44),
                lw - Inches(0.24), Inches(2.55), tab_items, font_size=9.8, space_after=6)

    # Sub-box inside Left Column: 3 Finishing Touches
    sub_y = ly + Inches(3.15)
    add_rect(slide, lx + Inches(0.14), sub_y, lw - Inches(0.28), Inches(2.42),
             C_ACCENT_SOFT, border_color=C_ACCENT, rounded=True)
    add_textbox(slide, lx + Inches(0.26), sub_y + Inches(0.08),
                lw - Inches(0.50), Inches(0.30),
                "Checklist Finishing Sebelum Final Submission (8 Jan 2027):",
                font_size=10.5, bold=True, color=C_PRIMARY)
    todo_items = [
        ("1. Geographic Hierarchy: ", "Buat hierarchy kelompok_pulau → provinsi di panel Data Tableau (Syarat A)."),
        ("2. Calc Field Tipe & Tanggal: ", "Tambahkan MAKEDATE(INT([tahun]), 1, 1) & STR([tahun]) agar Syarat D terpenuhi 100%."),
        ("3. Rapikan & Export .twbx: ", "Hapus tab draft (Dashboard 3 & 4), pastikan judul berbasis temuan + source note BPS, lalu simpan sebagai Packaged Workbook (.twbx)."),
        ("4. Report PDF (≤20 hal): ", "Lengkapi narasi 5 bab, 3 rekomendasi prioritas, limitasi, & AI-use statement di Appendix."),
    ]
    add_bullets(slide, lx + Inches(0.22), sub_y + Inches(0.40),
                lw - Inches(0.44), Inches(1.95), todo_items, font_size=9.3, space_after=4)

    # RIGHT TOP CARD: 3 Rekomendasi Prioritas untuk Bapanas 2027
    rx, ry, rw = Inches(6.50), Inches(1.25), Inches(6.38)
    rec_h = Inches(3.25)
    add_rect(slide, rx, ry, rw, rec_h, C_WHITE, border_color=C_BORDER)
    add_card_header(slide, rx, ry, rw,
                    "3 Rekomendasi Prioritas untuk Badan Pangan Nasional (Distribusi 2027)", C_SECONDARY)

    recs = [
        ("Prioritas 1 — Kunci Koridor Logistik Wilayah Defisit Kronis: ",
         "Alokasikan pasokan tetap lintas-pulau dari surplus terdekat: Sulsel & Jatim → Maluku, Maluku Utara, Papua Barat; Sumsel & Lampung → Kep. Riau, Riau, DKI Jakarta (12 wilayah <100 kg/jiwa)."),
        ("Prioritas 2 — Diversifikasi Sentra & Intensifikasi Yield: ",
         "Kurangi risiko konsentrasi 55,2% di Jawa dengan meningkatkan produktivitas sentra luar Jawa (Sumsel, Lampung, Sulsel) sekaligus menahan kontraksi di Jawa Tengah (-3,3%) & Aceh (-1,2%)."),
        ("Prioritas 3 — Buffer Stock Dinamis Berbasis Volatilitas YoY: ",
         "Tetapkan cadangan penyangga lebih besar bagi provinsi berayunan tinggi (NTT +36,8%, Papua* +61,3%, Malut -27,5%) dan monitor sentra tonase besar (Jabar ±1,6 jt ton) saat anomali iklim."),
    ]
    add_bullets(slide, rx + Inches(0.14), ry + Inches(0.44),
                rw - Inches(0.28), rec_h - Inches(0.52), recs, font_size=9.8, space_after=7)

    # RIGHT BOTTOM CARD: Poin Diskusi / Pertanyaan ke Dosen saat Mentoring
    q_y, q_h = Inches(4.65), Inches(2.35)
    add_rect(slide, rx, q_y, rw, q_h, C_MINT_SOFT, border_color=C_PRIMARY, rounded=True)
    add_card_header(slide, rx, q_y, rw,
                    "Poin Validasi & Pertanyaan untuk Dosen (Sesi Mentoring)", C_PRIMARY)

    q_items = [
        ("Penanganan Pemekaran Papua: ",
         "Apakah pendekatan kolom prov_komparabel & flag per_kapita_valid sudah tepat tanpa mengubah data mentah BPS?"),
        ("Pengecualian Tabel NTP: ",
         "Apakah sudah sesuai tidak menggabungkan tabel NTP karena fokus Stakeholder A adalah ketersediaan & distribusi padi?"),
        ("Alur Story & Presentasi ALP: ",
         "Apakah 6 Story Points di Tableau sudah cukup untuk presentasi ALP 10–12 menit, atau disarankan menambah slide pendukung?"),
    ]
    add_bullets(slide, rx + Inches(0.14), q_y + Inches(0.42),
                rw - Inches(0.28), q_h - Inches(0.48), q_items, font_size=9.6, space_after=6)


# ==============================================================================
# MAIN
# ==============================================================================
def main():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    build_slide_1(prs)
    build_slide_2(prs)
    build_slide_3(prs)

    prs.save(str(OUTPUT_FILE))
    print(f"[OK] Presentasi 3 slide berhasil dibuat: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
