import os
import json
import base64
import pandas as pd

csv_filename = "merged_dataset_padi.csv"
ipynb_filename = "AFL3_Topic4A_EDA_and_Analysis.ipynb"
assets_dir = "assets"
os.makedirs(assets_dir, exist_ok=True)

# 1. EKSTRAK GAMBAR DARI JUPYTER NOTEBOOK KE FOLDER assets/
extracted_images = []
if os.path.exists(ipynb_filename):
    with open(ipynb_filename, "r", encoding="utf-8") as f:
        nb = json.load(f)

    img_idx = 1
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            # Ambil baris komentar pertama di sel sebagai judul gambar jika ada
            source_lines = cell.get("source", [])
            caption = f"Visualisasi Analisis {img_idx}"
            for line in source_lines:
                clean_line = line.strip()
                if clean_line.startswith("#"):
                    caption = clean_line.lstrip("#").strip()
                    break

            for output in cell.get("outputs", []):
                data = output.get("data", {})
                if "image/png" in data:
                    img_b64 = data["image/png"]
                    if isinstance(img_b64, list):
                        img_b64 = "".join(img_b64)
                    img_name = f"chart_{img_idx:02d}.png"
                    img_path = os.path.join(assets_dir, img_name)
                    with open(img_path, "wb") as img_file:
                        img_file.write(base64.b64decode(img_b64))
                    extracted_images.append((img_name, caption))
                    img_idx += 1

print(f"Berhasil mengekstrak {len(extracted_images)} gambar dari {ipynb_filename} ke folder '{assets_dir}/'.")

# 2. BACA & HITUNG STATISTIK DETAIL DARI merged_dataset_padi.csv
def find_col(df, keywords):
    for col in df.columns:
        if any(kw in col.lower().strip() for kw in keywords):
            return col
    return None

if not os.path.exists(csv_filename):
    raise FileNotFoundError(f"File '{csv_filename}' tidak ditemukan di direktori kerja.")

df = pd.read_csv(csv_filename)
col_tahun = find_col(df, ["tahun", "year"])
col_prov = find_col(df, ["provinsi", "province", "prov"])
col_pulau = find_col(df, ["pulau", "island", "wilayah", "region"])
col_luas = find_col(df, ["luas"])
col_prod = find_col(df, ["produksi_ton", "produksi"])
col_penduduk = find_col(df, ["penduduk"])

for c in [col_luas, col_prod, col_penduduk]:
    if c:
        df[c] = pd.to_numeric(df[c], errors="coerce")

# Tabel Tren Tahunan (2021-2025)
tren_rows = []
prev_prod = None
for thn, grp in df.groupby(col_tahun):
    tot_luas = grp[col_luas].sum() / 1e6
    tot_prod = grp[col_prod].sum() / 1e6
    produktivitas = (grp[col_prod].sum() * 10) / grp[col_luas].sum()
    yoy_str = f"{((tot_prod - prev_prod) / prev_prod) * 100:+.2f}%" if prev_prod else "-"
    tren_rows.append(
        f"| {int(thn)} | {tot_luas:.2f} | {tot_prod:.2f} | {produktivitas:.2f} | {yoy_str} |"
    )
    prev_prod = tot_prod
tabel_tren_md = "\n".join(tren_rows)

# Tabel Kontribusi per Pulau (2021-2025)
total_prod_all = df[col_prod].sum()
pulau_grp = (
    df.groupby(col_pulau)
    .agg(luas=(col_luas, "sum"), prod=(col_prod, "sum"))
    .sort_values("prod", ascending=False)
)
pulau_rows = []
for pulau_name, row in pulau_grp.iterrows():
    share = (row["prod"] / total_prod_all) * 100
    prod_jt = row["prod"] / 1e6
    luas_jt = row["luas"] / 1e6
    prodtv = (row["prod"] * 10) / row["luas"]
    pulau_rows.append(
        f"| {pulau_name} | {luas_jt:.2f} | {prod_jt:.2f} | {prodtv:.2f} | {share:.2f}% |"
    )
tabel_pulau_md = "\n".join(pulau_rows)

# Top 5 Provinsi Produsen Terbesar (Akumulasi 2021-2025)
top_prov = (
    df.groupby([col_prov, col_pulau])
    .agg(prod=(col_prod, "sum"), luas=(col_luas, "sum"))
    .sort_values("prod", ascending=False)
    .head(5)
)
top_prov_rows = []
for rank, ((prov_name, pulau_name), row) in enumerate(top_prov.iterrows(), start=1):
    share = (row["prod"] / total_prod_all) * 100
    prod_jt = row["prod"] / 1e6
    prodtv = (row["prod"] * 10) / row["luas"]
    top_prov_rows.append(
        f"| {rank} | {prov_name} | {pulau_name} | {prod_jt:.2f} | {prodtv:.2f} | {share:.2f}% |"
    )
tabel_top_prov_md = "\n".join(top_prov_rows)

# Bagian Galeri Gambar Otomatis
if extracted_images:
    gallery_lines = []
    for img_name, caption in extracted_images:
        gallery_lines.append(f"### {caption}\n![{caption}](assets/{img_name})\n")
    gallery_md = "\n".join(gallery_lines)
else:
    gallery_md = (
        "> *Belum ada gambar output tersimpan di sel `.ipynb`. "
        "Jalankan seluruh sel di `AFL3_Topic4A_EDA_and_Analysis.ipynb` lalu save notebook sebelum menjalankan ulang `generate_readme.py`.*\n"
    )

# 3. SUSUN README.md LENGKAP
readme_content = f"""# Analisis Ketahanan & Produksi Padi Nasional Indonesia (2021–2025)

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Tableau](https://img.shields.io/badge/Tableau-Desktop%20%2F%20Public-E97627?logo=tableau&logoColor=white)](https://public.tableau.com/)
[![Data Source](https://img.shields.io/badge/Data-BPS%20Indonesia%20(2021--2025)-2E7D32)](https://www.bps.go.id/)

Repositori ini berisi *end-to-end* pipeline persiapan data, analisis eksploratif (EDA), laporan Excel terstruktur, serta dashboard interaktif **Tableau** untuk mendukung pengambilan keputusan strategis **Head of Food Availability — Badan Pangan Nasional (Bapanas)**.

---

## 1. Konteks Bisnis & Pertanyaan Analitis (Q1–Q4)

Sebagai pengambil kebijakan ketersediaan pangan nasional, Bapanas perlu memetakan kapasitas produksi gabah (GKG), kerentanan ketergantungan wilayah, serta kecukupan pasokan lokal di tingkat provinsi. Analisis ini dirancang untuk menjawab empat pertanyaan utama:

1. **Q1 — Dinamika Tren Nasional (2021–2025):** Bagaimana pergerakan luas panen, volume produksi gabah kering giling (GKG), dan tingkat produktivitas lahan secara agregat nasional?
2. **Q2 — Konsentrasi Geografis Antar-Pulau:** Seberapa besar ketergantungan pasokan padi nasional terhadap Pulau Jawa dibandingkan wilayah luar Jawa?
3. **Q3 — Kinerja Provinsi & Deteksi Anomali:** Provinsi mana saja yang menjadi tulang punggung produksi nasional, dan bagaimana dampak pemekaran wilayah terhadap tren historis?
4. **Q4 — Rasio Kecukupan Pangan Lokal (Per Kapita):** Provinsi mana saja yang mengalami surplus maupun defisit produksi padi relatif terhadap jumlah penduduknya?

---

## 2. Arsitektur Data & Metodologi Pembersihan

Dataset utama **`merged_dataset_padi.csv`** (**{len(df)} baris**, **{len(df.columns)} kolom**) dibangun dengan mengintegrasikan 5 dataset resmi **Badan Pusat Statistik (BPS)** rentang 2021–2025 pada tingkat *grain* `Provinsi x Tahun` (kamus data lengkap terdokumentasi di `merged_dataset_padi_documentation.xlsx`).

### Sumber Data & Aturan Agregasi
* **Luas Panen Padi (ha):** Luas panen bersih tahunan per provinsi (BPS).
* **Produksi Padi (ton GKG):** Total produksi dalam satuan Gabah Kering Giling (BPS).
* **Produktivitas (kuintal/ha):** Dihitung menggunakan pembobotan rasio total:
  $$\\text{{Produktivitas Agregat}} = \\frac{{\\sum \\text{{Produksi (ton)}} \\times 10}}{{\\sum \\text{{Luas Panen (ha)}}}}$$
  *(Menghindari bias rata-rata sederhana / Simpson's Paradox antar-provinsi dengan luas lahan berbeda).*
* **Jumlah Penduduk (ribu jiwa) & Produksi per Kapita (kg/jiwa):** Menggunakan pembobotan total penduduk valid untuk mengukur rasio ketersediaan lokal.
* **Penanganan Pemekaran Wilayah Papua (2023):** Penambahan 4 Daerah Otonomi Baru (Papua Selatan, Papua Tengah, Papua Pegunungan, Papua Barat Daya) mulai tahun 2023 ditandai secara eksplisit dengan kolom flag komparabilitas (`prov_komparabel` & `per_kapita_valid`) agar perhitungan *Year-over-Year (YoY)* historis tetap konsisten.

---

## 3. Ringkasan Hasil Kuantitatif

### A. Tren Produksi Padi Nasional (2021–2025)
| Tahun | Luas Panen (Juta Ha) | Produksi GKG (Juta Ton) | Produktivitas Agregat (ku/ha) | Pertumbuhan Produksi (YoY) |
| :---: | :---: | :---: | :---: | :---: |
{tabel_tren_md}

### B. Distribusi Produksi & Produktivitas Menurut Pulau (Akumulasi 2021–2025)
| Wilayah Pulau | Total Luas Panen (Juta Ha) | Total Produksi (Juta Ton) | Produktivitas Agregat (ku/ha) | Kontribusi Nasional |
| :--- | :---: | :---: | :---: | :---: |
{tabel_pulau_md}

### C. Top 5 Provinsi Produsen Padi Terbesar (Akumulasi 2021–2025)
| Peringkat | Provinsi | Pulau | Total Produksi (Juta Ton) | Produktivitas (ku/ha) | Pangsa Nasional |
| :---: | :--- | :--- | :---: | :---: | :---: |
{tabel_top_prov_md}

---

## 4. Visualisasi Hasil Analisis (Python EDA & Tableau)

### Dashboard Interaktif Tableau
*(Simpan screenshot dashboard Tableau Anda sebagai `assets/tableau_dashboard.png` agar otomatis tampil di bawah ini)*
![Dashboard Tableau Ketahanan Padi](assets/tableau_dashboard.png)

### Grafik Eksplorasi Data (`AFL3_Topic4A_EDA_and_Analysis.ipynb`)
{gallery_md}

---

## 5. Struktur Repositori & Panduan Reproduksi

```text
BI_AFL3-ALP/
├── assets/                                  # Hasil ekstraksi grafik Python & screenshot Tableau
├── AFL3_Topic4A_EDA_and_Analysis.ipynb      # Notebook utama pembersihan data, EDA & statistik
├── create_ipynb.py                          # Skrip generator struktur notebook
├── merged_dataset_padi.csv                  # Dataset bersih siap pakai untuk Tableau
├── merged_dataset_padi_documentation.xlsx   # Kamus data & metadata sumber BPS
├── hasil_analisis_4A_python.xlsx            # Output tabel agregasi & pengujian Python
├── dashboard_padi.twb                       # Workbook Tableau (Calculated Fields & Visualisasi)
├── generate_tableau.py                      # Skrip otomatis pembangun file dashboard_padi.twb
├── generate_readme.py                       # Skrip ekstraksi grafik & pembangun README.md
└── README.md                                # Dokumentasi utama proyek """