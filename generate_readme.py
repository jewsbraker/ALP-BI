import os
import json
import base64
import pandas as pd

csv_file = "merged_dataset_padi.csv"
ipynb_file = "AFL3_Topic4A_EDA_and_Analysis.ipynb"
os.makedirs("assets", exist_ok=True)

# 1. Ekstrak gambar grafik dari .ipynb
imgs = []
if os.path.exists(ipynb_file):
    nb = json.load(open(ipynb_file, "r", encoding="utf-8"))
    idx = 1
    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            cap = f"Visualisasi Analisis {idx}"
            for line in cell.get("source", []):
                if line.strip().startswith("#") and not line.strip().startswith("# %%"):
                    cap = line.strip().lstrip("#").strip()
                    break
            for out in cell.get("outputs", []):
                png = out.get("data", {}).get("image/png")
                if png:
                    if isinstance(png, list):
                        png = "".join(png)
                    fname = f"chart_{idx:02d}.png"
                    open(os.path.join("assets", fname), "wb").write(base64.b64decode(png))
                    imgs.append((fname, cap))
                    idx += 1

# 2. Baca CSV & hitung metrik utama
df = pd.read_csv(csv_file)
get_col = lambda kws: next((c for c in df.columns if any(k in c.lower() for k in kws)), None)

c_thn = get_col(["tahun"])
c_prv = get_col(["provinsi", "prov"])
c_plu = get_col(["pulau"])
c_lua = get_col(["luas"])
c_prd = get_col(["produksi_ton", "produksi"])
c_pdk = get_col(["penduduk"])
c_kap = get_col(["per_kapita_valid"])

for c in [c_lua, c_prd, c_pdk]:
    if c:
        df[c] = pd.to_numeric(df[c], errors="coerce")

# Q1: Tren tahunan
q1_md, prev = [], None
for thn, g in df.groupby(c_thn):
    luas_jt, prod_jt = g[c_lua].sum() / 1e6, g[c_prd].sum() / 1e6
    prodtv = (g[c_prd].sum() * 10) / g[c_lua].sum()
    yoy = f"{((prod_jt - prev) / prev) * 100:+.2f}%" if prev else "-"
    q1_md.append(f"| {int(thn)} | {luas_jt:.2f} | {prod_jt:.2f} | {prodtv:.2f} | {yoy} |")
    prev = prod_jt

# Q2: Distribusi per pulau
tot_prod = df[c_prd].sum()
q2_md, jawa_pct = [], 0.0
for plu, r in df.groupby(c_plu).agg(l=(c_lua, "sum"), p=(c_prd, "sum")).sort_values("p", ascending=False).iterrows():
    pct = (r["p"] / tot_prod) * 100
    if "jawa" in str(plu).lower():
        jawa_pct = pct
    q2_md.append(f"| {plu} | {r['l']/1e6:.2f} | {r['p']/1e6:.2f} | {(r['p']*10)/r['l']:.2f} | {pct:.2f}% |")

# Q3: Top 5 Provinsi
q3_md = []
top5 = df.groupby([c_prv, c_plu]).agg(l=(c_lua, "sum"), p=(c_prd, "sum")).sort_values("p", ascending=False).head(5)
for i, ((prv, plu), r) in enumerate(top5.iterrows(), 1):
    q3_md.append(f"| {i} | {prv} | {plu} | {r['p']/1e6:.2f} | {(r['p']*10)/r['l']:.2f} | {(r['p']/tot_prod)*100:.2f}% |")

# Q4: Surplus & Defisit per Kapita tahun terakhir
yr_max = int(df[c_thn].max())
d_last = df[df[c_thn] == yr_max].copy()
if c_kap:
    d_last = d_last[d_last[c_kap] == True]
d_last["pk"] = d_last[c_prd] / d_last[c_pdk]
d_last = d_last.dropna(subset=["pk"]).sort_values("pk", ascending=False)

q4_top = [f"| {i} | {r[c_prv]} | {r[c_plu]} | {r['pk']:.2f} | Surplus Tinggi |" for i, (_, r) in enumerate(d_last.head(5).iterrows(), 1)]
q4_bot = [f"| {i} | {r[c_prv]} | {r[c_plu]} | {r['pk']:.2f} | Defisit Lokal |" for i, (_, r) in enumerate(d_last.tail(5).iloc[::-1].iterrows(), 1)]

# 3. Susun baris README.md
lines = [
    "# Analisis Ketahanan & Produksi Padi Nasional Indonesia (2021–2025)",
    "",
    "Pipeline *end-to-end* Business Intelligence menggunakan data resmi **Badan Pusat Statistik (BPS)** untuk mendukung pengambilan keputusan **Head of Food Availability — Badan Pangan Nasional (Bapanas)**.",
    "",
    "## Ringkasan Eksekutif",
    f"- **Konsentrasi Geografis Tinggi:** Pulau Jawa menyumbang **{jawa_pct:.2f}%** total produksi padi nasional (2021–2025).",
    f"- **Dataset Terintegrasi:** `{csv_file}` ({len(df)} baris, {len(df.columns)} kolom) dengan flag pemekaran 4 DOB Papua (2023) dan pembobotan rasio agregat.",
    "",
    "## 1. Tren Produksi Nasional 2021–2025 (Q1)",
    "| Tahun | Luas Panen (Juta Ha) | Produksi GKG (Juta Ton) | Produktivitas (ku/ha) | YoY |",
    "| :---: | :---: | :---: | :---: | :---: |",
    *q1_md,
    "",
    "## 2. Kontribusi Menurut Pulau (Q2)",
    "| Pulau | Total Luas (Juta Ha) | Total Produksi (Juta Ton) | Produktivitas (ku/ha) | Pangsa |",
    "| :--- | :---: | :---: | :---: | :---: |",
    *q2_md,
    "",
    "## 3. Top 5 Provinsi Produsen Terbesar (Q3)",
    "| Rank | Provinsi | Pulau | Total Produksi (Juta Ton) | Produktivitas (ku/ha) | Pangsa |",
    "| :---: | :--- | :--- | :---: | :---: | :---: |",
    *q3_md,
    "",
    f"## 4. Produksi per Kapita Tahun {yr_max} (Q4)",
    "### Top 5 Provinsi Surplus Tertinggi",
    "| Rank | Provinsi | Pulau | Produksi per Kapita (kg/jiwa) | Status |",
    "| :---: | :--- | :--- | :---: | :--- |",
    *q4_top,
    "",
    "### 5 Provinsi Defisit / Terendah",
    "| Rank | Provinsi | Pulau | Produksi per Kapita (kg/jiwa) | Status |",
    "| :---: | :--- | :--- | :---: | :--- |",
    *q4_bot,
    "",
    "## 5. Visualisasi Dashboard Tableau & Python EDA",
    "### Dashboard Interaktif Tableau (`dashboard_padi.twb`)",
    "![Dashboard Tableau](assets/tableau_dashboard.png)",
    "",
    "### Grafik Eksplorasi Data (`AFL3_Topic4A_EDA_and_Analysis.ipynb`)",
]

for fname, cap in imgs:
    lines.extend([f"#### {cap}", f"![{cap}](assets/{fname})", ""])

lines.extend([
    "## 6. Cara Menjalankan Ulang",
    "1. Jalankan seluruh sel `AFL3_Topic4A_EDA_and_Analysis.ipynb` lalu tekan `Ctrl+S`.",
    "2. Jalankan `python generate_tableau.py` untuk membangun `dashboard_padi.twb`.",
    "3. Jalankan `python generate_readme.py` untuk memperbarui grafik dan `README.md`.",
])

with open("README.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print("SUKSES: README.md berhasil dibuat! Ukuran:", os.path.getsize("README.md"), "bytes")