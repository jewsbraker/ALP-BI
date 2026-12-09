import os
import json
import base64
import pandas as pd

csv_file = "merged_dataset_padi.csv"
ipynb_file = "AFL3_Topic4A_EDA_and_Analysis.ipynb"
os.makedirs("assets", exist_ok=True)

# 1. Ekstrak gambar grafik dari .ipynb ke folder assets/
imgs = []
if os.path.exists(ipynb_file):
    with open(ipynb_file, "r", encoding="utf-8") as f:
        nb = json.load(f)
    idx = 1
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            cap = f"Visualisasi Analisis {idx}"
            for line in cell.get("source", []):
                clean = line.strip()
                if clean.startswith("#") and not clean.startswith("# %%"):
                    cap = clean.lstrip("#").strip()
                    break
            for out in cell.get("outputs", []):
                png = out.get("data", {}).get("image/png")
                if png:
                    if isinstance(png, list):
                        png = "".join(png)
                    fname = f"chart_{idx:02d}.png"
                    with open(os.path.join("assets", fname), "wb") as img_f:
                        img_f.write(base64.b64decode(png))
                    imgs.append((fname, cap))
                    idx += 1

# 2. Baca dataset & hitung metrik utama (Q1 - Q4)
if not os.path.exists(csv_file):
    raise FileNotFoundError(f"File '{csv_file}' tidak ditemukan di folder ini.")

df = pd.read_csv(csv_file)
get_col = lambda kws: next((c for c in df.columns if any(k in c.lower().strip() for k in kws)), None)

c_thn = get_col(["tahun", "year"])
c_prv = get_col(["provinsi", "province", "prov"])
c_plu = get_col(["kelompok_pulau", "pulau", "island"])
c_lua = get_col(["luas_panen_ha", "luas"])
c_prd = get_col(["produksi_padi_ton", "produksi_ton", "produksi"])
c_pdk = get_col(["penduduk_jiwa", "penduduk"])
c_kap = get_col(["per_kapita_valid", "kapita_valid"])

for c in [c_lua, c_prd, c_pdk]:
    if c:
        df[c] = pd.to_numeric(df[c], errors="coerce")

# Q1: Tren tahunan nasional
q1_md, prev, stats_yr = [], None, {}
for thn, g in df.groupby(c_thn):
    yr = int(thn)
    luas_jt = g[c_lua].sum() / 1e6
    prod_jt = g[c_prd].sum() / 1e6
    prodtv = (g[c_prd].sum() * 10) / g[c_lua].sum()
    yoy_val = ((prod_jt - prev) / prev) * 100 if prev else None
    yoy_str = f"{yoy_val:+.2f}%" if yoy_val is not None else "-"
    stats_yr[yr] = {"prod": prod_jt, "prodtv": prodtv, "yoy": yoy_val or 0.0}
    q1_md.append(f"| {yr} | {luas_jt:.2f} | {prod_jt:.2f} | {prodtv:.2f} | {yoy_str} |")
    prev = prod_jt

# Q2: Distribusi antar-pulau
tot_prod = df[c_prd].sum()
q2_md, jawa_pct = [], 0.0
pulau_agg = df.groupby(c_plu).agg(l=(c_lua, "sum"), p=(c_prd, "sum")).sort_values("p", ascending=False)
for plu, r in pulau_agg.iterrows():
    pct = (r["p"] / tot_prod) * 100
    if "jawa" in str(plu).lower():
        jawa_pct = pct
    q2_md.append(f"| {plu} | {r['l']/1e6:.2f} | {r['p']/1e6:.2f} | {(r['p']*10)/r['l']:.2f} | {pct:.2f}% |")

# Q3: Top 5 Provinsi Produsen
q3_md = []
top5 = df.groupby([c_prv, c_plu]).agg(l=(c_lua, "sum"), p=(c_prd, "sum")).sort_values("p", ascending=False).head(5)
for i, ((prv, plu), r) in enumerate(top5.iterrows(), 1):
    q3_md.append(f"| {i} | {prv} | {plu} | {r['p']/1e6:.2f} | {(r['p']*10)/r['l']:.2f} | {(r['p']/tot_prod)*100:.2f}% |")

# Q4: Surplus & Defisit per Kapita tahun terakhir
yr_max = int(df[c_thn].max())
d_last = df[df[c_thn] == yr_max].copy()
if c_kap:
    d_last = d_last[d_last[c_kap].astype(str) == "True"]

# Cek satuan penduduk (jiwa vs ribu jiwa)
scale_pk = 1000.0 if d_last[c_pdk].median() > 100000 else 1.0
d_last["pk"] = (d_last[c_prd] * scale_pk) / d_last[c_pdk]
d_last = d_last.dropna(subset=["pk"]).sort_values("pk", ascending=False)

q4_top = [f"| {i} | {r[c_prv]} | {r[c_plu]} | {r['pk']:.2f} | Surplus Tinggi |" for i, (_, r) in enumerate(d_last.head(5).iterrows(), 1)]
q4_bot = [f"| {i} | {r[c_prv]} | {r[c_plu]} | {r['pk']:.2f} | Defisit / Ketergantungan Pasokan |" for i, (_, r) in enumerate(d_last.tail(5).iloc[::-1].iterrows(), 1)]

prod_last = stats_yr.get(yr_max, {}).get("prod", 0.0)
yoy_last = stats_yr.get(yr_max, {}).get("yoy", 0.0)
prodtv_last = stats_yr.get(yr_max, {}).get("prodtv", 0.0)

# 3. Susun baris README.md lengkap
lines = [
    "# Analisis Ketahanan & Produksi Padi Nasional Indonesia (2021–2025)",
    "",
    "[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)",
    "[![Tableau](https://img.shields.io/badge/Tableau-Desktop%20%2F%20Public-E97627?logo=tableau&logoColor=white)](https://public.tableau.com/)",
    "[![Data Source](https://img.shields.io/badge/Sumber%20Data-BPS%20Indonesia%20(2021--2025)-2E7D32)](https://www.bps.go.id/)",
    "",
    "Pipeline *end-to-end* Business Intelligence menggunakan data resmi **Badan Pusat Statistik (BPS)** untuk mendukung pengambilan keputusan strategis **Head of Food Availability — Badan Pangan Nasional (Bapanas)**.",
    "",
    "> **Integrasi Tableau Tersedia di Repositori Ini:** Gunakan file Tableau Data Source **`Padi_BPS_2021_2025.tds`** (lengkap dengan seluruh *Calculated Fields* & *Geographic Roles* siap pakai) dan ikuti panduan lengkap pembuatan visualisasi Q1–Q4 pada **[`TABLEAU_TUTORIAL.md`](TABLEAU_TUTORIAL.md)**.",
    "",
    "---",
    "",
    "## Ringkasan Eksekutif (*Executive Summary*)",
    f"- **Kinerja Produksi Tahun {yr_max}:** Produksi padi nasional mencapai **{prod_last:.2f} juta ton GKG** (**{yoy_last:+.2f}% YoY**) dengan produktivitas agregat **{prodtv_last:.2f} kuintal/ha**.",
    f"- **Konsentrasi Geografis Tinggi:** Pulau Jawa menyumbang **{jawa_pct:.2f}%** total produksi padi nasional sepanjang 2021–2025.",
    f"- **Deliverable Lengkap:** Mencakup notebook analisis (`AFL3_Topic4A_EDA_and_Analysis.ipynb`), dataset bersih (`merged_dataset_padi.csv`), laporan Excel (`hasil_analisis_4A_python.xlsx`), sumber data Tableau (`Padi_BPS_2021_2025.tds`), serta panduan visualisasi (`TABLEAU_TUTORIAL.md`).",
    "",
    "---",
    "",
    "## 1. Hasil Analisis Kuantitatif (Q1–Q4)",
    "",
    "### A. Tren Produksi, Luas Panen & Produktivitas Nasional (Q1)",
    "| Tahun | Luas Panen (Juta Ha) | Produksi GKG (Juta Ton) | Produktivitas Agregat (ku/ha) | Pertumbuhan (YoY) |",
    "| :---: | :---: | :---: | :---: | :---: |",
    *q1_md,
    "",
    "### B. Kontribusi & Produktivitas Menurut Pulau (Q2)",
    "| Wilayah Pulau | Total Luas Panen (Juta Ha) | Total Produksi (Juta Ton) | Produktivitas Agregat (ku/ha) | Pangsa Nasional |",
    "| :--- | :---: | :---: | :---: | :---: |",
    *q2_md,
    "",
    "### C. Top 5 Provinsi Produsen Padi Terbesar (Akumulasi 2021–2025) (Q3)",
    "| Peringkat | Provinsi | Pulau | Total Produksi (Juta Ton) | Produktivitas (ku/ha) | Pangsa Nasional |",
    "| :---: | :--- | :--- | :---: | :---: | :---: |",
    *q3_md,
    "",
    f"### D. Pemetaan Rasio Produksi per Kapita Tahun {yr_max} (Q4)",
    "",
    "**Top 5 Provinsi Surplus Tertinggi:**",
    "| Peringkat | Provinsi | Pulau | Produksi per Kapita (kg/jiwa) | Status |",
    "| :---: | :--- | :--- | :---: | :--- |",
    *q4_top,
    "",
    "**5 Provinsi Rasio Terendah / Defisit Lokal:**",
    "| Peringkat | Provinsi | Pulau | Produksi per Kapita (kg/jiwa) | Status |",
    "| :---: | :--- | :--- | :---: | :--- |",
    *q4_bot,
    "",
    "---",
    "",
    "## 2. Visualisasi Tableau & Python EDA",
    "",
    "### A. Sumber Data & Panduan Dashboard Tableau",
    "- **File Data Source:** `Padi_BPS_2021_2025.tds` (dihasilkan otomatis oleh `generate_tableau.py` dari `merged_dataset_padi.csv`).",
    "- **Panduan Langkah demi Langkah:** Baca **[`TABLEAU_TUTORIAL.md`](TABLEAU_TUTORIAL.md)** untuk membangun 4 *worksheet* (Q1–Q4) dan `Executive_Dashboard_Padi`.",
    "",
    "![Dashboard Tableau Ketahanan Padi](assets/tableau_dashboard.png)",
    "",
    "### B. Galeri Grafik Eksplorasi Data (`AFL3_Topic4A_EDA_and_Analysis.ipynb`)",
]

for fname, cap in imgs:
    lines.extend([f"#### {cap}", f"![{cap}](assets/{fname})", ""])

lines.extend([
    "---",
    "",
    "## 3. Struktur Repositori & Panduan Menjalankan",
    "```text",
    "ALP-BI/",
    "├── assets/                                  # Grafik hasil ekstraksi Python & screenshot Tableau",
    "├── AFL3_Topic4A_EDA_and_Analysis.ipynb      # Notebook utama pembersihan data, EDA & statistik",
    "├── create_ipynb.py                          # Skrip generator struktur notebook",
    "├── merged_dataset_padi.csv                  # Dataset bersih siap pakai untuk Tableau",
    "├── merged_dataset_padi_documentation.xlsx   # Kamus data & metadata sumber BPS",
    "├── hasil_analisis_4A_python.xlsx            # Output tabel agregasi & ringkasan analisis Python",
    "├── Padi_BPS_2021_2025.tds                   # Tableau Data Source siap pakai (Calculated Fields)",
    "├── generate_tableau.py                      # Skrip pembangun file Padi_BPS_2021_2025.tds",
    "├── generate_tableau_tutorial.py             # Skrip pembuat panduan TABLEAU_TUTORIAL.md",
    "├── generate_readme.py                       # Skrip ekstraksi grafik & pembangun README.md",
    "├── TABLEAU_TUTORIAL.md                      # Tutorial pembuatan visualisasi & dashboard Tableau",
    "└── README.md                                # Dokumentasi utama repositori",
    "```",
    "",
    "### Langkah Reproduksi",
    "1. Jalankan seluruh sel pada `AFL3_Topic4A_EDA_and_Analysis.ipynb` lalu tekan `Ctrl + S`.",
    "2. Jalankan `python generate_tableau.py` untuk menghasilkan `Padi_BPS_2021_2025.tds`, lalu ikuti panduan di `TABLEAU_TUTORIAL.md`.",
    "3. Jalankan `python generate_tableau_tutorial.py` dan `python generate_readme.py` untuk memperbarui seluruh dokumentasi.",
])

with open("README.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"SUKSES: README.md diperbarui ({os.path.getsize('README.md')} bytes) dengan tautan Padi_BPS_2021_2025.tds & TABLEAU_TUTORIAL.md.")