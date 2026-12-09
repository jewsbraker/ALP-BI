import pandas as pd
import numpy as np
import json

# Let's build the entire Jupyter Notebook (.ipynb) by actually executing all cells and capturing real outputs, plots (PNG embedded as base64 in cell outputs!), and stdout!
# Wait: building a valid .ipynb JSON with actual executed outputs and base64 images makes it look 100% ready-to-run AND immediately viewable in VS Code / Jupyter / GitHub!

import io
import base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

# Set clean visual style
plt.rcParams['figure.dpi'] = 120
plt.rcParams['savefig.dpi'] = 120
sns.set_theme(style="whitegrid", palette="deep")

cells = []

def add_md(source_text):
    lines = [line + "\n" for line in source_text.strip().split("\n")]
    if lines:
        lines[-1] = lines[-1].rstrip("\n")
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": lines
    })

exec_env = {}
exec_count = 1

def add_code(code_text):
    global exec_count
    lines = [line + "\n" for line in code_text.strip().split("\n")]
    if lines:
        lines[-1] = lines[-1].rstrip("\n")
    
    # Capture stdout and any matplotlib figures created
    old_stdout = io.StringIO()
    import sys
    sys_stdout_orig = sys.stdout
    sys.stdout = old_stdout
    
    plt.close('all')
    outputs = []
    try:
        exec(code_text, exec_env)
    finally:
        sys.stdout = sys_stdout_orig
    
    stdout_val = old_stdout.getvalue()
    if stdout_val:
        out_lines = [l + "\n" for l in stdout_val.split("\n")]
        if out_lines and out_lines[-1] == "\n":
            out_lines.pop()
        if out_lines:
            out_lines[-1] = out_lines[-1].rstrip("\n")
        outputs.append({
            "name": "stdout",
            "output_type": "stream",
            "text": out_lines
        })
    
    for fig_num in plt.get_fignums():
        fig = plt.figure(fig_num)
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight')
        buf.seek(0)
        img_b64 = base64.b64encode(buf.read()).decode('utf-8')
        outputs.append({
            "data": {
                "image/png": img_b64,
                "text/plain": ["<Figure>"]
            },
            "metadata": {},
            "output_type": "display_data"
        })
    plt.close('all')
    
    cells.append({
        "cell_type": "code",
        "execution_count": exec_count,
        "metadata": {},
        "outputs": outputs,
        "source": lines
    })
    exec_count += 1

# --- BUILD NOTEBOOK CONTENT ---

add_md("""# Business Intelligence AFL-3 & ALP — Topic 4A: Food & Agriculture
**Stakeholder:** Head of Food Availability, National Food Agency (*Badan Pangan Nasional* / Bapanas)  
**Dataset Utama:** `merged_dataset_padi.csv` (hasil penggabungan data BPS 2021–2025: Luas Panen, Produktivitas, Produksi Padi, Kependudukan, dan `00_Master_Provinsi.xlsx`)

### Tujuan Notebook Ini
1. **Load & Validasi Dataset:** Memuat `merged_dataset_padi.csv`, memeriksa *grain* (`province x year`), tipe data, dan flag pemekaran Papua (`prov_komparabel` & `per_kapita_valid`).
2. **Exploratory Data Analysis (EDA):** Statistik deskriptif, tren nasional 2021–2025, perbandingan antar-pulau (*island group*), dan identifikasi outlier/anomali data.
3. **Menjawab 4 Pertanyaan Stakeholder 4A:**
   - **Q1:** Provinsi produsen padi terbesar & tingkat konsentrasi produksi nasional (Pareto).
   - **Q2:** Provinsi dengan produksi padi per kapita terendah & tren ketergantungan pangan dari waktu ke waktu.
   - **Q3:** Dekomposisi pertumbuhan produksi produsen utama: ekspansi **Luas Panen** vs peningkatan **Produktivitas**.
   - **Q4:** Provinsi dengan gejolak (*swing*) produksi tahunan (YoY) terbesar dan tahun kejadiannya.
4. **Blueprint & Export ke Tableau:** Menghasilkan tabel agregasi siap pakai dan panduan lengkap rumus *Calculated Fields*, *LOD Expressions*, *Table Calculations*, serta susunan *Dashboard & Story* untuk Tableau.""")

add_md("""## 1. Setup Library & Load Dataset
Dataset yang digunakan adalah **`merged_dataset_padi.csv`** (atau sheet `Data` dari `merged_dataset_padi_documentation.xlsx`), karena:
- Sudah menggabungkan tabel **Produksi Padi** + **Penduduk** + **Master Provinsi** (kode BPS, pulau, ibu kota, koordinat lat/long).
- Sudah menangani pemekaran 4 provinsi baru Papua lewat kolom `prov_komparabel` dan `per_kapita_valid`.
- Tabel **NTP (Nilai Tukar Petani)** memang tidak digabungkan karena hanya relevan untuk Stakeholder 4B, bukan untuk perencanaan distribusi stok beras Bapanas (Stakeholder 4A).""")

add_code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
pd.options.display.float_format = '{:,.2f}'.format

# Load merged dataset langsung dari GitHub (otomatis tanpa upload manual di Colab/Jupyter)
url_csv = 'https://raw.githubusercontent.com/jewsbraker/ALP-BI/Main/merged_dataset_padi.csv'
try:
    df = pd.read_csv(url_csv)
except Exception:
    df = pd.read_csv('merged_dataset_padi.csv')

print(f"Shape dataset : {df.shape[0]} baris x {df.shape[1]} kolom")
print(f"Rentang tahun : {df['tahun'].min()} - {df['tahun'].max()}")
print(f"Jumlah provinsi unik (kode_prov) : {df['kode_prov'].nunique()}")
print(f"Jumlah grup komparabel (batas lama) : {df['kode_prov_komparabel'].nunique()}")
print(f"Duplikat key (kode_prov, tahun) : {df.duplicated(subset=['kode_prov', 'tahun']).sum()}")
df.head(5)""")

add_md("""### 1.1 Pemeriksaan Tipe Data, Missing Values, dan Anomali Pemekaran Papua
Sebelum analisis, kita pastikan angka tersimpan numerik dan mengecek baris mana saja yang memiliki `NaN` atau `per_kapita_valid == 'No'`.""")

add_code("""info_summary = pd.DataFrame({
    'dtype': df.dtypes,
    'non_null': df.notnull().sum(),
    'missing': df.isnull().sum(),
    'unique': df.nunique()
})
print("=== RINGKASAN STRUKTUR KOLOM ===")
print(info_summary)

print("\\n=== BARIS DENGAN CATATAN KHUSUS / PER KAPITA TIDAK VALID ===")
print(df[df['per_kapita_valid'] == 'No'][['kode_prov', 'provinsi', 'tahun', 'status_wilayah', 'produksi_padi_ton', 'penduduk_jiwa', 'catatan_data']].to_string(index=False))""")

add_md("""## 2. Exploratory Data Analysis (EDA)
### 2.1 Tren Nasional 2021–2025 & Statistik Deskriptif
**Catatan Metodologi Penting (untuk Python & Tableau):**
- **Produktivitas agregat** tidak boleh dirata-rata langsung (`AVG`), melainkan dihitung dari rasio total: $\\frac{\\sum \\text{Produksi (ton)} \\times 10}{\\sum \\text{Luas Panen (ha)}}$ (dalam ku/ha).
- **Produksi per kapita agregat** dihitung dari rasio total: $\\frac{\\sum \\text{Produksi (ton)} \\times 1000}{\\sum \\text{Penduduk (jiwa)}}$ (dalam kg gabah/orang/tahun).""")

add_code("""# Agregasi Tren Nasional 2021-2025
nasional = df.groupby('tahun', as_index=False).agg(
    jumlah_provinsi=('kode_prov', 'count'),
    total_luas_panen_ha=('luas_panen_ha', 'sum'),
    total_produksi_ton=('produksi_padi_ton', 'sum'),
    total_penduduk_jiwa=('penduduk_jiwa', 'sum')
)
nasional['produktivitas_nasional_kuha'] = (nasional['total_produksi_ton'] * 10) / nasional['total_luas_panen_ha']
nasional['padi_per_kapita_kg'] = (nasional['total_produksi_ton'] * 1000) / nasional['total_penduduk_jiwa']
nasional['yoy_produksi_pct'] = nasional['total_produksi_ton'].pct_change() * 100

print("=== TREN PADI NASIONAL INDONESIA (2021-2025) ===")
print(nasional.to_string(index=False))

print("\\n=== STATISTIK DESKRIPTIF PROVINSI (TAHUN 2025) ===")
df_2025 = df[df['tahun'] == 2025].copy()
df_2025['padi_per_kapita_kg'] = (df_2025['produksi_padi_ton'] * 1000) / df_2025['penduduk_jiwa']
print(df_2025[['luas_panen_ha', 'produktivitas_kuha', 'produksi_padi_ton', 'penduduk_jiwa', 'padi_per_kapita_kg']].describe())""")

add_code("""# Visualisasi EDA 1: Tren Nasional Produksi, Luas Panen, dan Produktivitas (2021-2025)
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))

# Plot 1: Produksi Padi
bars = axes[0].bar(nasional['tahun'].astype(str), nasional['total_produksi_ton'] / 1e6, color='#2b5c8f', width=0.55)
axes[0].set_title('Total Produksi Padi Nasional (Juta Ton)', fontweight='bold')
axes[0].set_ylabel('Juta Ton Gabah')
axes[0].set_ylim(0, 70)
for b in bars:
    axes[0].text(b.get_x() + b.get_width()/2, b.get_height() + 1.2, f"{b.get_height():.2f}", ha='center', fontsize=9, fontweight='bold')

# Plot 2: Luas Panen
axes[1].plot(nasional['tahun'].astype(str), nasional['total_luas_panen_ha'] / 1e6, marker='o', linewidth=2.5, color='#d95f02')
axes[1].set_title('Total Luas Panen Nasional (Juta Ha)', fontweight='bold')
axes[1].set_ylabel('Juta Hektare')
axes[1].set_ylim(9.5, 11.8)
for x, y in zip(nasional['tahun'].astype(str), nasional['total_luas_panen_ha'] / 1e6):
    axes[1].text(x, y + 0.08, f"{y:.2f}", ha='center', fontsize=9)

# Plot 3: Produktivitas Tertimbang
axes[2].plot(nasional['tahun'].astype(str), nasional['produktivitas_nasional_kuha'], marker='s', linewidth=2.5, color='#1b9e77')
axes[2].set_title('Produktivitas Nasional Tertimbang (Ku/Ha)', fontweight='bold')
axes[2].set_ylabel('Kuintal / Hektare')
axes[2].set_ylim(50, 55)
for x, y in zip(nasional['tahun'].astype(str), nasional['produktivitas_nasional_kuha']):
    axes[2].text(x, y + 0.15, f"{y:.2f}", ha='center', fontsize=9)

plt.suptitle('EDA Nasional: Rebound Produksi Padi 2025 Menembus 60,21 Juta Ton (+13,29% YoY)', fontsize=13, fontweight='bold', y=1.03)
plt.tight_layout()
plt.show()""")

add_md("""### 2.2 EDA Regional Menurut Kelompok Pulau (*Island Group*)
Membandingkan kontribusi produksi vs pangsa populasi antar-wilayah untuk melihat ketimpangan spasial pasokan beras Indonesia.""")

add_code("""pulau_2025 = df_2025.groupby('kelompok_pulau', as_index=False).agg(
    jumlah_prov=('kode_prov', 'count'),
    produksi_ton=('produksi_padi_ton', 'sum'),
    luas_panen_ha=('luas_panen_ha', 'sum'),
    penduduk_jiwa=('penduduk_jiwa', 'sum')
)
pulau_2025['share_produksi_pct'] = pulau_2025['produksi_ton'] / pulau_2025['produksi_ton'].sum() * 100
pulau_2025['share_penduduk_pct'] = pulau_2025['penduduk_jiwa'] / pulau_2025['penduduk_jiwa'].sum() * 100
pulau_2025['produktivitas_kuha'] = pulau_2025['produksi_ton'] * 10 / pulau_2025['luas_panen_ha']
pulau_2025['per_kapita_kg'] = pulau_2025['produksi_ton'] * 1000 / pulau_2025['penduduk_jiwa']
pulau_2025 = pulau_2025.sort_values('produksi_ton', ascending=False)

print("=== PERBANDINGAN ANTAR-PULAU (2025) ===")
print(pulau_2025.to_string(index=False))

# Visualisasi EDA 2: Share Produksi vs Share Penduduk per Pulau
fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(pulau_2025))
w = 0.36
ax.bar(x - w/2, pulau_2025['share_produksi_pct'], width=w, label='Pangsa Produksi Padi (%)', color='#2b5c8f')
ax.bar(x + w/2, pulau_2025['share_penduduk_pct'], width=w, label='Pangsa Penduduk (%)', color='#e08214')
ax.set_xticks(x)
ax.set_xticklabels(pulau_2025['kelompok_pulau'], rotation=15)
ax.set_ylabel('Persentase dari Total Nasional (%)')
ax.set_title('Jawa Menyumbang 53,95% Produksi Padi Nasional, Sementara Sulawesi Surplus Signifikan (2025)', fontweight='bold')
ax.legend()
for i, (p1, p2) in enumerate(zip(pulau_2025['share_produksi_pct'], pulau_2025['share_penduduk_pct'])):
    ax.text(i - w/2, p1 + 0.8, f"{p1:.1f}%", ha='center', fontsize=8.5)
    ax.text(i + w/2, p2 + 0.8, f"{p2:.1f}%", ha='center', fontsize=8.5)
plt.tight_layout()
plt.show()""")

add_md("""---
## 3. Menjawab Pertanyaan Stakeholder 4A (Badan Pangan Nasional)

### Question 1: Provinsi Mana yang Memproduksi Padi Terbanyak, dan Seberapa Terkonsentrasi Produksi Nasional?
Kita evaluasi peringkat provinsi pada **2025** dan rata-rata kumulatif **2021–2025**, lengkap dengan kurva Pareto (*cumulative share*).""")

add_code("""# Q1: Ranking & Pareto Konsentrasi Produksi (2025 & Kumulatif 2021-2025)
q1_2025 = df[df['tahun'] == 2025][['kode_prov', 'provinsi', 'kelompok_pulau', 'produksi_padi_ton', 'kelas_produksi']].copy()
q1_2025 = q1_2025.sort_values('produksi_padi_ton', ascending=False).reset_index(drop=True)
q1_2025['rank_2025'] = q1_2025.index + 1
q1_2025['share_2025_pct'] = q1_2025['produksi_padi_ton'] / q1_2025['produksi_padi_ton'].sum() * 100
q1_2025['cum_share_2025_pct'] = q1_2025['share_2025_pct'].cumsum()

# Hitung juga share kumulatif 5 tahun (2021-2025)
q1_5yr = df.groupby(['kode_prov', 'provinsi'], as_index=False)['produksi_padi_ton'].sum().rename(columns={'produksi_padi_ton': 'total_5yr_ton'})
q1_5yr = q1_5yr.sort_values('total_5yr_ton', ascending=False).reset_index(drop=True)
q1_5yr['share_5yr_pct'] = q1_5yr['total_5yr_ton'] / q1_5yr['total_5yr_ton'].sum() * 100
q1_5yr['cum_share_5yr_pct'] = q1_5yr['share_5yr_pct'].cumsum()

print("=== TOP 12 PRODUSEN PADI INDONESIA (2025) ===")
print(q1_2025[['rank_2025', 'provinsi', 'kelompok_pulau', 'produksi_padi_ton', 'share_2025_pct', 'cum_share_2025_pct', 'kelas_produksi']].head(12).to_string(index=False))

top5_share_2025 = q1_2025.head(5)['share_2025_pct'].sum()
top6_share_2025 = q1_2025.head(6)['share_2025_pct'].sum()
top10_share_2025 = q1_2025.head(10)['share_2025_pct'].sum()
print(f"\\nKonsentrasi 2025 -> Top 5: {top5_share_2025:.2f}% | Top 6 (kelas Major >=3 Jt ton): {top6_share_2025:.2f}% | Top 10: {top10_share_2025:.2f}%")""")

add_code("""# Visualisasi Q1: Pareto Chart Top 15 Provinsi Produsen Padi (2025)
top15 = q1_2025.head(15)

fig, ax1 = plt.subplots(figsize=(13, 5.5))
colors = ['#1b4f72' if c == 'Major (>=3 million t)' else '#5dade2' for c in top15['kelas_produksi']]
bars = ax1.bar(top15['provinsi'], top15['produksi_padi_ton'] / 1e6, color=colors)
ax1.set_ylabel('Produksi Padi 2025 (Juta Ton)', color='#1b4f72', fontweight='bold')
ax1.tick_params(axis='x', rotation=35)
ax1.set_ylim(0, 12)

for b in bars:
    ax1.text(b.get_x() + b.get_width()/2, b.get_height() + 0.18, f"{b.get_height():.2f}", ha='center', fontsize=8.5)

ax2 = ax1.twinx()
ax2.plot(top15['provinsi'], top15['cum_share_2025_pct'], color='#c0392b', marker='o', linewidth=2.2, label='Pangsa Kumulatif (%)')
ax2.axhline(64.88, color='#c0392b', linestyle='--', alpha=0.6)
ax2.text(10.5, 67, 'Top 5 Provinsi = 64,88% Nasional', color='#c0392b', fontweight='bold', fontsize=9.5)
ax2.set_ylabel('Pangsa Kumulatif Nasional (%)', color='#c0392b', fontweight='bold')
ax2.set_ylim(0, 105)
ax2.grid(False)

plt.title('Q1: Top 5 Provinsi Menghasilkan 64,88% Padi Nasional (Top 6 Kelas Major = 70,28%) pada 2025', fontweight='bold', fontsize=12)
plt.tight_layout()
plt.show()""")

add_md("""**Temuan Kunci Q1:**
- **5 Provinsi Teratas (2025):** Jawa Timur (10,44 juta ton / 17,34%), Jawa Barat (10,23 juta ton / 16,99%), Jawa Tengah (9,30 juta ton / 15,45%), Sulawesi Selatan (5,47 juta ton / 9,08%), dan Sumatera Selatan (3,63 juta ton / 6,02%). Kelimanya menyumbang **64,88%** produksi nasional.
- **6 Provinsi Kategori `Major (>=3 million t)`:** Dengan masuknya Lampung (3,25 juta ton / 5,40%) ke atas batas 3 juta ton pada 2025, 6 provinsi utama menguasai **70,28%** pasokan gabah Indonesia.

---
### Question 2: Provinsi Mana yang Produksi Padinya Rendah Relatif Terhadap Populasi (Per Kapita), dan Apakah Ketergantungannya Meningkat?
Untuk membandingkan tren **2021 vs 2025** secara adil lintas pemekaran Papua, kita gunakan `prov_komparabel` (34 entitas batas lama) sekaligus menampilkan rincian **38 provinsi aktual di tahun 2025**.""")

add_code("""# Q2A: Analisis Lintas Waktu (2021-2025) Menggunakan Batas Komparabel (34 Entitas)
# Penting: Untuk Papua (old boundary) & Papua Barat (old boundary), jumlahkan produksi dan penduduk per tahun
comp_yr = df.groupby(['kode_prov_komparabel', 'prov_komparabel', 'kelompok_pulau', 'tahun'], as_index=False).agg(
    produksi_padi_ton=('produksi_padi_ton', 'sum'),
    penduduk_jiwa=('penduduk_jiwa', 'sum'),
    n_missing_pop=('penduduk_jiwa', lambda s: s.isnull().sum())
)
# Tahun 2023 pada grup Papua & Papua Barat memiliki penduduk NaN pada provinsi baru (hanya induk yang terisi), jadi tandai NaN agar tidak bias
comp_yr.loc[comp_yr['n_missing_pop'] > 0, 'penduduk_jiwa'] = np.nan
comp_yr['padi_per_kapita_kg'] = (comp_yr['produksi_padi_ton'] * 1000) / comp_yr['penduduk_jiwa']

# Pivot tabel per kapita 2021 - 2025
piv_pk = comp_yr.pivot(index=['kode_prov_komparabel', 'prov_komparabel', 'kelompok_pulau'], columns='tahun', values='padi_per_kapita_kg').reset_index()
piv_pk['change_2021_2025_kg'] = piv_pk[2025] - piv_pk[2021]
piv_pk['change_2021_2025_pct'] = (piv_pk[2025] - piv_pk[2021]) / piv_pk[2021] * 100
piv_pk = piv_pk.sort_values(2025, ascending=True)

print("=== 15 PROVINSI / WILAYAH KOMPARABEL DENGAN PRODUKSI PER KAPITA TERENDAH (2021-2025, kg/jiwa/tahun) ===")
print(piv_pk[['prov_komparabel', 'kelompok_pulau', 2021, 2022, 2023, 2024, 2025, 'change_2021_2025_kg', 'change_2021_2025_pct']].head(15).to_string(index=False))

# Q2B: Snapshot 38 Provinsi Aktual Tahun 2025 (Defisit Terberat)
df_2025_pk = df[df['tahun'] == 2025].copy()
df_2025_pk['padi_per_kapita_kg'] = (df_2025_pk['produksi_padi_ton'] * 1000) / df_2025_pk['penduduk_jiwa']
print("\\n=== 12 PROVINSI AKTUAL DENGAN PADI PER KAPITA TERENDAH TAHUN 2025 (38 PROVINSI) ===")
print(df_2025_pk.sort_values('padi_per_kapita_kg')[['provinsi', 'kelompok_pulau', 'produksi_padi_ton', 'penduduk_jiwa', 'padi_per_kapita_kg', 'kelas_per_kapita']].head(12).to_string(index=False))""")

add_code("""# Visualisasi Q2: Produksi Padi Per Kapita 2021 vs 2025 pada 14 Wilayah Defisit (Batas Komparabel)
low_14 = piv_pk.head(14).sort_values(2025, ascending=True)

fig, ax = plt.subplots(figsize=(12, 6))
y = np.arange(len(low_14))
h = 0.36
ax.barh(y - h/2, low_14[2021], height=h, label='2021 (kg/kapita)', color='#95a5a6')
ax.barh(y + h/2, low_14[2025], height=h, label='2025 (kg/kapita)', color='#c0392b')
ax.axvline(100, color='#d35400', linestyle='--', linewidth=1.3, label='Batas Kelas Low (<100 kg/kapita)')

ax.set_yticks(y)
ax.set_yticklabels(low_14['prov_komparabel'])
ax.set_xlabel('Produksi Padi per Kapita (kg gabah / orang / tahun)')
ax.set_title('Q2: 14 Wilayah Komparabel Berstatus Low (<100 kg/kapita) — Papua Lama & DKI Jakarta Makin Defisit', fontweight='bold')
ax.legend(loc='lower right')

for i, (v21, v25) in enumerate(zip(low_14[2021], low_14[2025])):
    ax.text(max(v21, v25) + 1.5, i, f"2021: {v21:.1f} -> 2025: {v25:.1f}", va='center', fontsize=8.5)

ax.set_xlim(0, 125)
plt.tight_layout()
plt.show()""")

add_md("""**Temuan Kunci Q2:**
- **14 wilayah komparabel** (setara **18 provinsi aktual** di 2025 setelah pemekaran Papua) masuk kategori `Low (<100 kg/kapita)` — jauh di bawah estimasi kebutuhan konsumsi beras nasional (~110–115 kg beras/kapita atau setara ~180–190 kg gabah/kapita).
- **Defisit Terberat (2025):** DKI Jakarta (0,14 kg/kapita), Papua Pegunungan (0,23 kg/kapita), Kepulauan Riau (0,31 kg/kapita), Papua Barat Daya (1,30 kg/kapita), Papua induk (1,73 kg/kapita), dan Papua Tengah (2,55 kg/kapita).
- **Siapa yang Makin Bergantung (2021 → 2025)?** DKI Jakarta (-54,5% per kapita), Kepulauan Riau (-23,0%), Maluku (-16,0%), Papua Barat (old boundary, -50,1%), dan Papua (old boundary, -45,2% karena pertumbuhan penduduk terus naik sementara produksi stagnan/terkonsentrasi hanya di Papua Selatan).

---
### Question 3: Apakah Pertumbuhan Produksi pada Produsen Utama Didorong oleh Luas Panen atau Produktivitas?
Kita gunakan dekomposisi logaritmik (atau kontribusi perubahan 2021 → 2025):  
Karena $\\text{Produksi} = \\text{Luas Panen} \\times \\frac{\\text{Produktivitas}}{10}$, maka:
$$\\ln\\left(\\frac{P_{2025}}{P_{2021}}\\right) = \\ln\\left(\\frac{A_{2025}}{A_{2021}}\\right) + \\ln\\left(\\frac{Y_{2025}}{Y_{2021}}\\right)$$
Rumus eksak ini membagi persentase kontribusi **Ekspansi Lahan (Area)** vs **Peningkatan Hasil/Ha (Yield/Productivity)** sehingga totalnya tepat **100%**.""")

add_code("""# Q3: Dekomposisi Pertumbuhan Produksi (2021 vs 2025) pada Top 10 Produsen Utama
top10_codes = q1_2025.head(10)['kode_prov'].tolist()
df_top10 = df[df['kode_prov'].isin(top10_codes) & df['tahun'].isin([2021, 2025])].copy()

p21 = df_top10[df_top10['tahun'] == 2021].set_index('kode_prov')
p25 = df_top10[df_top10['tahun'] == 2025].set_index('kode_prov')

decomp = pd.DataFrame({
    'provinsi': p25['provinsi'],
    'prod_2021_ton': p21['produksi_padi_ton'],
    'prod_2025_ton': p25['produksi_padi_ton'],
    'prod_growth_pct': (p25['produksi_padi_ton'] - p21['produksi_padi_ton']) / p21['produksi_padi_ton'] * 100,
    'area_2021_ha': p21['luas_panen_ha'],
    'area_2025_ha': p25['luas_panen_ha'],
    'area_growth_pct': (p25['luas_panen_ha'] - p21['luas_panen_ha']) / p21['luas_panen_ha'] * 100,
    'yield_2021_kuha': p21['produktivitas_kuha'],
    'yield_2025_kuha': p25['produktivitas_kuha'],
    'yield_growth_pct': (p25['produktivitas_kuha'] - p21['produktivitas_kuha']) / p21['produktivitas_kuha'] * 100,
})

# Log decomposition share
ln_p = np.log(decomp['prod_2025_ton'] / decomp['prod_2021_ton'])
ln_a = np.log(decomp['area_2025_ha'] / decomp['area_2021_ha'])
ln_y = np.log(decomp['yield_2025_kuha'] / decomp['yield_2021_kuha'])

decomp['kontribusi_luas_pct'] = (ln_a / ln_p) * 100
decomp['kontribusi_produktivitas_pct'] = (ln_y / ln_p) * 100
decomp['pendorong_utama'] = np.where(
    decomp['prod_growth_pct'] < 0, 'Kontraksi (Turun)',
    np.where(decomp['area_growth_pct'] > decomp['yield_growth_pct'], 'Dominan Luas Panen', 'Dominan Produktivitas')
)

decomp = decomp.sort_values('prod_2025_ton', ascending=False).reset_index()
print("=== DEKOMPOSISI PERTUMBUHAN PRODUKSI TOP 10 PRODUSEN (2021 vs 2025) ===")
print(decomp[['provinsi', 'prod_growth_pct', 'area_growth_pct', 'yield_growth_pct', 'kontribusi_luas_pct', 'kontribusi_produktivitas_pct', 'pendorong_utama']].to_string(index=False))""")

add_code("""# Visualisasi Q3: Perbandingan Pertumbuhan Luas Panen vs Produktivitas (2021-2025) pada Top 10 Produsen
fig, ax = plt.subplots(figsize=(12, 5.5))
x = np.arange(len(decomp))
w = 0.27

ax.bar(x - w, decomp['prod_growth_pct'], width=w, label='Pertumbuhan Produksi (%)', color='#1b4f72')
ax.bar(x, decomp['area_growth_pct'], width=w, label='Pertumbuhan Luas Panen (%)', color='#27ae60')
ax.bar(x + w, decomp['yield_growth_pct'], width=w, label='Pertumbuhan Produktivitas (%)', color='#f39c12')
ax.axhline(0, color='black', linewidth=0.9)

ax.set_xticks(x)
ax.set_xticklabels(decomp['provinsi'], rotation=30, ha='right')
ax.set_ylabel('Perubahan 2021 -> 2025 (%)')
ax.set_title('Q3: Lonjakan Produksi Top Produsen (2021-2025) Mayoritas Didorong Ekspansi Luas Panen', fontweight='bold')
ax.legend()

for i, r in decomp.iterrows():
    ax.text(i - w, r['prod_growth_pct'] + (0.8 if r['prod_growth_pct'] >= 0 else -1.8), f"{r['prod_growth_pct']:.1f}%", ha='center', fontsize=8, fontweight='bold')

plt.tight_layout()
plt.show()""")

add_md("""**Temuan Kunci Q3:**
- **Mayoritas produsen utama tumbuh karena ekspansi Luas Panen (intensitas tanam/IP naik pada 2025):**
  - **Sumatera Selatan (+42,10% produksi):** 70,7% kontribusi berasal dari perluasan luas panen (+28,23%), ditambah kenaikan produktivitas (+10,81%).
  - **Sumatera Utara (+37,35% produksi):** 103,7% didorong luas panen (+38,82%), sementara produktivitas justru sedikit turun (-1,06%).
  - **Lampung (+30,87% produksi):** 73,2% dari luas panen (+21,74%) vs 26,8% dari produktivitas (+7,48%).
  - **Jawa Barat (+12,21% produksi) & Jawa Timur (+6,63% produksi):** Keduanya juga didominasi perluasan luas panen (+9,43% dan +5,37%) dibanding kenaikan produktivitas (+2,55% dan +1,20%).
- **Pengecualian:** **Jawa Tengah (-3,27%)** dan **Aceh (-1,19%)** mengalami sedikit kontraksi dibanding 2021 karena penyusutan luas panen (-1,28% dan -4,67%) meski produktivitas Aceh naik +3,65%.

---
### Question 4: Provinsi Mana yang Mengalami Gejolak (*Swing*) Produksi Tahunan Terbesar, dan Kapan Terjadinya?
Untuk analisis *swing* YoY (2021–2025):
1. Kita gunakan `prov_komparabel` agar pemekaran Papua tidak menghasilkan penurunan buatan (-98%) pada 2023.
2. Kita pisahkan provinsi berbasis produksi sangat kecil (`< 5.000 ton`, seperti DKI Jakarta dan Kepulauan Riau) sebagaimana ditandai di kolom `catatan_data`, karena perubahan beberapa ratus ton saja memicu persentase ekstrem yang tidak berdampak besar pada neraca beras nasional.""")

add_code("""# Q4: Analisis Volatilitas / Swing YoY (2021-2025) pada 34 Wilayah Komparabel
comp_swing = df.groupby(['kode_prov_komparabel', 'prov_komparabel', 'kelompok_pulau', 'tahun'], as_index=False).agg(
    produksi_padi_ton=('produksi_padi_ton', 'sum'),
    luas_panen_ha=('luas_panen_ha', 'sum')
).sort_values(['kode_prov_komparabel', 'tahun'])

comp_swing['prev_prod_ton'] = comp_swing.groupby('kode_prov_komparabel')['produksi_padi_ton'].shift(1)
comp_swing['yoy_diff_ton'] = comp_swing['produksi_padi_ton'] - comp_swing['prev_prod_ton']
comp_swing['yoy_pct'] = (comp_swing['yoy_diff_ton'] / comp_swing['prev_prod_ton']) * 100
comp_swing['abs_yoy_pct'] = comp_swing['yoy_pct'].abs()

valid_swings = comp_swing.dropna(subset=['yoy_pct']).copy()

# Pisahkan basis produksi substantif (>= 5.000 ton) vs basis mikro (< 5.000 ton)
avg_prod = valid_swings.groupby('kode_prov_komparabel')['produksi_padi_ton'].mean()
micro_codes = avg_prod[avg_prod < 5000].index.tolist()

substantive_swings = valid_swings[~valid_swings['kode_prov_komparabel'].isin(micro_codes)].copy()
micro_swings = valid_swings[valid_swings['kode_prov_komparabel'].isin(micro_codes)].copy()

print("=== TOP 12 SWING PERSENTASE TERBESAR (BASIS PRODUKSI >= 5.000 TON) ===")
print(substantive_swings.sort_values('abs_yoy_pct', ascending=False)[['prov_komparabel', 'tahun', 'prev_prod_ton', 'produksi_padi_ton', 'yoy_diff_ton', 'yoy_pct']].head(12).to_string(index=False))

print("\\n=== TOP 10 SWING VOLUME TONASE TERBESAR (DAMPAK NYATA KE STOK NASIONAL) ===")
substantive_swings['abs_diff_ton'] = substantive_swings['yoy_diff_ton'].abs()
print(substantive_swings.sort_values('abs_diff_ton', ascending=False)[['prov_komparabel', 'tahun', 'prev_prod_ton', 'produksi_padi_ton', 'yoy_diff_ton', 'yoy_pct']].head(10).to_string(index=False))

print("\\n=== CATATAN BASIS MIKRO (< 5.000 TON) YANG DIISOLASI ===")
print(micro_swings.sort_values('abs_yoy_pct', ascending=False)[['prov_komparabel', 'tahun', 'produksi_padi_ton', 'yoy_pct']].head(4).to_string(index=False))""")

add_code("""# Visualisasi Q4: Swing Persentase Terbesar (Substantive Producers) & Swing Tonase Terbesar
fig, axes = plt.subplots(1, 2, figsize=(15, 5.5))

# Panel Kiri: Top 10 Swing % (Basis >= 5.000 ton)
top_pct = substantive_swings.sort_values('abs_yoy_pct', ascending=False).head(10).copy()
top_pct['label'] = top_pct['prov_komparabel'] + " (" + top_pct['tahun'].astype(str) + ")"
top_pct = top_pct.sort_values('yoy_pct')
colors_pct = ['#c0392b' if v < 0 else '#27ae60' for v in top_pct['yoy_pct']]
axes[0].barh(top_pct['label'], top_pct['yoy_pct'], color=colors_pct)
axes[0].axvline(0, color='black', linewidth=0.8)
axes[0].set_title('Top 10 Swing Persentase YoY (Basis >= 5.000 Ton)', fontweight='bold')
axes[0].set_xlabel('Perubahan YoY (%)')
for i, v in enumerate(top_pct['yoy_pct']):
    axes[0].text(v + (1.2 if v >= 0 else -1.2), i, f"{v:+.1f}%", va='center', ha='left' if v >= 0 else 'right', fontsize=8.5)
axes[0].set_xlim(-35, 78)

# Panel Kanan: Top 10 Swing Tonase Absolut (Juta Ton)
top_ton = substantive_swings.sort_values('abs_diff_ton', ascending=False).head(10).copy()
top_ton['label'] = top_ton['prov_komparabel'] + " (" + top_ton['tahun'].astype(str) + ")"
top_ton = top_ton.sort_values('yoy_diff_ton')
colors_ton = ['#c0392b' if v < 0 else '#2b5c8f' for v in top_ton['yoy_diff_ton']]
axes[1].barh(top_ton['label'], top_ton['yoy_diff_ton'] / 1e6, color=colors_ton)
axes[1].axvline(0, color='black', linewidth=0.8)
axes[1].set_title('Top 10 Swing Volume Absolut YoY (Juta Ton)', fontweight='bold')
axes[1].set_xlabel('Selisih Produksi YoY (Juta Ton)')
for i, v in enumerate(top_ton['yoy_diff_ton'] / 1e6):
    axes[1].text(v + (0.05 if v >= 0 else -0.05), i, f"{v:+.2f} Jt", va='center', ha='left' if v >= 0 else 'right', fontsize=8.5)
axes[1].set_xlim(-0.85, 2.0)

plt.suptitle('Q4: Tahun 2025 Mencatat Rebound Masif di Papua Lama, Jambi, NTT, dan Sentra Utama Jawa-Sumatera', fontweight='bold', fontsize=12, y=1.02)
plt.tight_layout()
plt.show()""")

add_md("""**Temuan Kunci Q4:**
- **Swing Persentase Terbesar (Basis Produksi $\\ge 5.000$ ton):**
  1. **Papua (old boundary) pada 2025 (+61,60% YoY):** Melonjak dari 228,51 ribu ton (2024) menjadi 368,55 ribu ton (2025), didorong ekspansi panen di Papua Selatan (Merauke).
  2. **Nusa Tenggara Timur pada 2025 (+36,81% YoY):** Naik dari 707,79 ribu ton ke 968,32 ribu ton.
  3. **Jambi pada 2025 (+30,88% YoY):** Naik dari 281,02 ribu ton ke 367,79 ribu ton.
  4. **Kalimantan Utara pada 2025 (+26,46% YoY)** & **2024 (+27,45% YoY)**, serta **Sumatera Utara pada 2025 (+24,84% YoY)** dan **Sumatera Selatan pada 2025 (+24,67% YoY)**.
  5. **Penurunan Terdalam:** **Papua (old boundary) pada 2023 (-24,14% YoY)** akibat dampak El Nino 2023, diikuti **Maluku Utara pada 2025 (-27,51% YoY)** dan **Maluku pada 2022 (-20,72% YoY)**.
- **Swing Tonase Terbesar (Dampak Fisik ke Neraca Beras Nasional):**
  - Pada **2025**, **Jawa Barat (+1,60 juta ton / +18,54%)**, **Jawa Timur (+1,17 juta ton / +12,60%)**, **Sumatera Selatan (+717,61 ribu ton / +24,67%)**, **Sulawesi Selatan (+648,16 ribu ton / +13,45%)**, dan **Sumatera Utara (+547,78 ribu ton / +24,84%)** menjadi penyumbang utama pemulihan stok nasional setelah penurunan beruntun di 2023–2024.
- **Outlier Basis Mikro (`< 5.000 ton`):** Kepulauan Riau (+125,51% di 2025 dari 305 ton ke 688 ton) dan DKI Jakarta (-35,53% di 2025) dipisahkan secara eksplisit agar tidak menyesatkan prioritas logistik Bapanas.

---
## 4. Export Ringkasan Tabel & Panduan Konversi ke Tableau (`.twbx`)
Meskipun Tableau akan membaca langsung file **`merged_dataset_padi.csv`** (agar semua *Calculated Fields*, *LOD*, *Table Calc*, dan *Parameter* dinamis berjalan sesuai rubrik AFL-3), kita dapat menyimpan hasil ringkasan analisis Python ke Excel (`hasil_analisis_4A_python.xlsx`) sebagai referensi validasi angka saat membuat worksheet di Tableau.""")

add_code("""# Export hasil analisis ke Excel untuk cross-check angka di Tableau & Laporan PDF
with pd.ExcelWriter('hasil_analisis_4A_python.xlsx', engine='openpyxl') as writer:
    nasional.to_excel(writer, sheet_name='Tren_Nasional', index=False)
    q1_2025.to_excel(writer, sheet_name='Q1_Konsentrasi_2025', index=False)
    piv_pk.to_excel(writer, sheet_name='Q2_PerKapita_Komparabel', index=False)
    decomp.to_excel(writer, sheet_name='Q3_Dekomposisi_Top10', index=False)
    substantive_swings.sort_values('abs_yoy_pct', ascending=False).to_excel(writer, sheet_name='Q4_Swing_YoY', index=False)

print("Berhasil menyimpan 'hasil_analisis_4A_python.xlsx' sebagai pembanding angka Tableau & Laporan.")""")

add_md("""### Panduan Pemetaan Visualisasi Python → Tableau (Memenuhi Seluruh Rubrik AFL-3)
Gunakan **`merged_dataset_padi.csv`** sebagai *Data Source* utama di Tableau Desktop/Public:

1. **Hierarki Geografis & Set:**
   - Buat hierarki `kelompok_pulau` → `provinsi` (dan gunakan `latitude` / `longitude` dari dataset pada Map agar 4 provinsi baru Papua muncul tepat di ibu kotanya).
   - Buat **Set** `Top 6 Major Producers` (Jawa Timur, Jawa Barat, Jawa Tengah, Sulawesi Selatan, Sumatera Selatan, Lampung).
2. **4 Calculated Fields Wajib (Minimal 4):**
   - **Type Conversion & Date Function:** `Tanggal Tahun` = `MAKEDATE(INT([tahun]), 1, 1)`
   - **Weighted Aggregate (Produktivitas):** `Produktivitas Tertimbang (Ku/Ha)` = `SUM([produksi_padi_ton]) * 10 / SUM([luas_panen_ha])`
   - **Weighted Aggregate (Per Kapita):** `Padi per Kapita (kg)` = `SUM(IF [per_kapita_valid] = 'Yes' THEN [produksi_padi_ton] END) * 1000 / SUM(IF [per_kapita_valid] = 'Yes' THEN [penduduk_jiwa] END)`
   - **LOD Expression (Benchmark Nasional):** `Produksi Nasional Tahunan` = `{FIXED [tahun] : SUM([produksi_padi_ton])}` (lalu hitung `% Pangsa Nasional` = `SUM([produksi_padi_ton]) / SUM([Produksi Nasional Tahunan])`)
3. **Parameter & Table Calculations:**
   - Buat **Parameter** `Top N Provinsi` (Integer, default `5`, range `3–15`) dan `Batas Basis Produksi Min (Ton)` (default `5000`) untuk memfilter bias provinsi mikro pada grafik Q4.
   - Gunakan **Table Calculations**: `Percent of Total`, `Running Total` (untuk Q1 Pareto), dan `Percent Difference` across `tahun` (untuk Q4 YoY Swing).
4. **6 Core Visualizations + Map:**
   - *Map:* Symbol/Filled Map `provinsi` memakai `latitude` & `longitude` (ukuran = `SUM(produksi_padi_ton)`, warna = `kelas_per_kapita`).
   - *Part-to-whole (Q1):* Treemap / Pareto Bar + Running Total `% Pangsa Nasional`.
   - *Spreadsheet-style Highlight Table (Q2):* `prov_komparabel` × `tahun` menampilkan `Padi per Kapita (kg)`.
   - *Time-based & Comparison (Q3):* Dual-axis Line/Bar `luas_panen_ha` vs `Produktivitas Tertimbang (Ku/Ha)` dengan *Context Filter* pada Top Producers.
   - *Distribution & Relationship:* Box-and-Whisker Plot `Produktivitas Tertimbang` per `kelompok_pulau` + Scatter Plot `luas_panen_ha` vs `produksi_padi_ton` dengan *Trend Line*.
   - *YoY Swing Bar Chart (Q4):* Horizontal Bar `Percent Difference` produksi berdasarkan `prov_komparabel`.""")

notebook_obj = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.11"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 4
}

with open("AFL3_Topic4A_EDA_and_Analysis.ipynb", "w", encoding="utf-8") as f:
    json.dump(notebook_obj, f, ensure_ascii=False, indent=2)

print("Notebook AFL3_Topic4A_EDA_and_Analysis.ipynb sukses dibuat dengan total", len(cells), "cells!")