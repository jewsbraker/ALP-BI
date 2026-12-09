# Analisis Ketahanan & Produksi Padi Nasional Indonesia (2021–2025)

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tableau](https://img.shields.io/badge/Tableau-Desktop%20%2F%20Public-E97627?logo=tableau&logoColor=white)](https://public.tableau.com/)
[![Data Source](https://img.shields.io/badge/Sumber%20Data-BPS%20Indonesia%20(2021--2025)-2E7D32)](https://www.bps.go.id/)

Pipeline *end-to-end* Business Intelligence menggunakan data resmi **Badan Pusat Statistik (BPS)** untuk mendukung pengambilan keputusan strategis **Head of Food Availability — Badan Pangan Nasional (Bapanas)**.

> **File Workbook Tableau (`dashboard_padi.twb`) tersedia langsung di repositori ini** beserta skrip generatornya (`generate_tableau.py`), laporan Excel (`hasil_analisis_4A_python.xlsx`), dan dataset bersih (`merged_dataset_padi.csv`) sehingga dapat langsung dibuka dan dieksplorasi secara interaktif di Tableau Desktop maupun Tableau Public.

---

## Ringkasan Eksekutif (*Executive Summary*)
- **Kinerja Produksi Tahun 2025:** Produksi padi nasional mencapai **60.21 juta ton GKG** (**+13.29% YoY**) dengan produktivitas agregat **53.18 kuintal/ha**.
- **Konsentrasi Geografis Tinggi:** Pulau Jawa menyumbang **55.19%** total produksi padi nasional sepanjang 2021–2025, menciptakan kerentanan rantai pasok terhadap gangguan iklim dan konversi lahan di Pulau Jawa.
- **Kualitas & Tata Kelola Data:** Dataset `merged_dataset_padi.csv` (**182 baris**, **22 kolom**) dilengkapi flag komparabilitas pemekaran 4 DOB Papua (2023) dan pembobotan rasio agregat.

---

## 1. Konteks Bisnis & Pertanyaan Analitis (Q1–Q4)
- **Stakeholder:** *Head of Food Availability* — Badan Pangan Nasional (Bapanas).
- **Q1 (Tren Nasional):** Dinamika luas panen, produksi gabah (GKG), dan produktivitas nasional periode 2021–2025.
- **Q2 (Konsentrasi Geografis):** Tingkat ketergantungan pasokan beras nasional terhadap Pulau Jawa vs wilayah luar Jawa.
- **Q3 (Kinerja Provinsi & Anomali):** Provinsi motor produksi utama serta penanganan anomali pemekaran wilayah Papua (2023).
- **Q4 (Kecukupan Pangan Lokal):** Pemetaan provinsi surplus vs defisit berdasarkan rasio produksi padi per kapita.

---

## 2. Metodologi & Tata Kelola Data (*Data Governance*)
Dataset `merged_dataset_padi.csv` menggabungkan 5 sumber data resmi BPS (2021–2025) pada tingkat *grain* **`Provinsi x Tahun`** (kamus data tersedia di `merged_dataset_padi_documentation.xlsx`):
- **Agregasi Rasio Terbobot:** Produktivitas agregat dihitung dengan `(SUM(Produksi) * 10) / SUM(Luas Panen)` dan produksi per kapita dengan `SUM(Produksi) / SUM(Penduduk)` guna menghindari bias *Simpson's Paradox*.
- **Penanganan Pemekaran 4 DOB Papua (2023):** Penambahan Papua Selatan, Papua Tengah, Papua Pegunungan, dan Papua Barat Daya ditandai dengan kolom flag boolean (`prov_komparabel` & `per_kapita_valid`) agar perhitungan pertumbuhan historis (*YoY*) tetap konsisten.
- **Pengecualian Variabel NTP:** Nilai Tukar Petani tidak digabungkan karena memiliki dimensi kesejahteraan harga petani yang terpisah dari neraca fisik ketersediaan gabah.

---

## 3. Hasil Analisis Kuantitatif (Q1–Q4)

### A. Tren Produksi, Luas Panen & Produktivitas Nasional (Q1)
| Tahun | Luas Panen (Juta Ha) | Produksi GKG (Juta Ton) | Produktivitas Agregat (ku/ha) | Pertumbuhan (YoY) |
| :---: | :---: | :---: | :---: | :---: |
| 2021 | 10.41 | 54.42 | 52.26 | - |
| 2022 | 10.45 | 54.75 | 52.38 | +0.61% |
| 2023 | 10.21 | 53.98 | 52.85 | -1.40% |
| 2024 | 10.05 | 53.14 | 52.90 | -1.55% |
| 2025 | 11.32 | 60.21 | 53.18 | +13.29% |

### B. Kontribusi & Produktivitas Menurut Pulau (Q2)
| Wilayah Pulau | Total Luas Panen (Juta Ha) | Total Produksi (Juta Ton) | Produktivitas Agregat (ku/ha) | Pangsa Nasional |
| :--- | :---: | :---: | :---: | :---: |
| Jawa | 27.08 | 152.60 | 56.36 | 55.19% |
| Sumatera | 11.29 | 58.86 | 52.14 | 21.29% |
| Sulawesi | 7.39 | 36.61 | 49.56 | 13.24% |
| Bali & Nusa Tenggara | 2.89 | 14.70 | 50.90 | 5.32% |
| Kalimantan | 3.32 | 11.73 | 35.28 | 4.24% |
| Papua | 0.32 | 1.39 | 43.44 | 0.50% |
| Maluku | 0.16 | 0.62 | 38.31 | 0.22% |

### C. Top 5 Provinsi Produsen Padi Terbesar (Akumulasi 2021–2025) (Q3)
| Peringkat | Provinsi | Pulau | Total Produksi (Juta Ton) | Produktivitas (ku/ha) | Pangsa Nasional |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | 35 | Jawa | 48.74 | 56.69 | 17.63% |
| 2 | 32 | Jawa | 46.54 | 57.59 | 16.83% |
| 3 | 33 | Jawa | 46.25 | 56.01 | 16.73% |
| 4 | 73 | Sulawesi | 25.61 | 51.39 | 9.26% |
| 5 | 16 | Sumatera | 14.70 | 55.02 | 5.32% |

### D. Pemetaan Rasio Produksi per Kapita Tahun 2025 (Q4)

**Top 5 Provinsi Surplus Tertinggi:**
| Peringkat | Provinsi | Pulau | Produksi per Kapita (kg/jiwa) | Status |
| :---: | :--- | :--- | :---: | :--- |

**5 Provinsi Rasio Terendah / Defisit Lokal:**
| Peringkat | Provinsi | Pulau | Produksi per Kapita (kg/jiwa) | Status |
| :---: | :--- | :--- | :---: | :--- |

---

## 4. Visualisasi Dashboard Tableau & Python EDA

### A. File & Spesifikasi Workbook Tableau (`dashboard_padi.twb`)
File **`dashboard_padi.twb`** sudah tersedia di repositori ini dan dapat langsung dibuka di **Tableau Desktop / Tableau Public** menggunakan sumber data `merged_dataset_padi.csv`. Calculated Fields yang tertanam di dalamnya:
- `Produktivitas Agregat (ku/ha)`: `(SUM([produksi_ton]) * 10) / SUM([luas_panen_ha])`
- `Produksi per Kapita Agregat (kg/jiwa)`: `SUM(IIF([per_kapita_valid], [produksi_ton], NULL)) / SUM(IIF([per_kapita_valid], [penduduk_ribu], NULL))`
- `Produksi (Juta Ton)` & `Luas Panen (Juta Ha)`
- `Status Pemekaran Papua`: Pemisah otomatis provinsi komparabel (2021–2025) vs DOB Papua (mulai 2023)

*(Untuk menampilkan pratinjau visual dashboard Tableau di bawah ini, ekspor gambar dari Tableau ke `assets/tableau_dashboard.png`)*
![Dashboard Tableau Ketahanan Padi](assets/tableau_dashboard.png)

### B. Galeri Grafik Eksplorasi Data (`AFL3_Topic4A_EDA_and_Analysis.ipynb`)
#### Visualisasi EDA 1: Tren Nasional Produksi, Luas Panen, dan Produktivitas (2021-2025)
![Visualisasi EDA 1: Tren Nasional Produksi, Luas Panen, dan Produktivitas (2021-2025)](assets/chart_01.png)

#### Visualisasi EDA 2: Share Produksi vs Share Penduduk per Pulau
![Visualisasi EDA 2: Share Produksi vs Share Penduduk per Pulau](assets/chart_02.png)

#### Visualisasi Q1: Pareto Chart Top 15 Provinsi Produsen Padi (2025)
![Visualisasi Q1: Pareto Chart Top 15 Provinsi Produsen Padi (2025)](assets/chart_03.png)

#### Visualisasi Q2: Produksi Padi Per Kapita 2021 vs 2025 pada 14 Wilayah Defisit (Batas Komparabel)
![Visualisasi Q2: Produksi Padi Per Kapita 2021 vs 2025 pada 14 Wilayah Defisit (Batas Komparabel)](assets/chart_04.png)

#### Visualisasi Q3: Perbandingan Pertumbuhan Luas Panen vs Produktivitas (2021-2025) pada Top 10 Produsen
![Visualisasi Q3: Perbandingan Pertumbuhan Luas Panen vs Produktivitas (2021-2025) pada Top 10 Produsen](assets/chart_05.png)

#### Visualisasi Q4: Swing Persentase Terbesar (Substantive Producers) & Swing Tonase Terbesar
![Visualisasi Q4: Swing Persentase Terbesar (Substantive Producers) & Swing Tonase Terbesar](assets/chart_06.png)

---

## 5. Rekomendasi Strategis untuk Bapanas
1. **Diversifikasi Lumbung Pangan Luar Jawa:** Meningkatkan investasi irigasi teknis dan mekanisasi di sentra produktif luar Jawa (Sumatera Selatan, Sulawesi Selatan, Kalimantan Selatan) untuk mengurangi ketergantungan **55.19%** pada Pulau Jawa.
2. **Penguatan Koridor Logistik Beras Antar-Pulau:** Memprioritaskan distribusi Cadangan Beras Pemerintah (CBP) dari provinsi surplus tinggi ke provinsi defisit struktural (DKI Jakarta, Kepulauan Riau, Papua, Maluku).
3. **Proteksi Lahan Sawah Dilindungi (LSD):** Memperketat pengendalian alih fungsi lahan sawah di sentra utama Pulau Jawa (Jawa Timur, Jawa Tengah, Jawa Barat).

---

## 6. Struktur Repositori & Panduan Menjalankan
```text
ALP-BI/
├── assets/                                  # Grafik hasil ekstraksi Python & screenshot Tableau
├── AFL3_Topic4A_EDA_and_Analysis.ipynb      # Notebook utama pembersihan data, EDA & statistik
├── create_ipynb.py                          # Skrip generator struktur notebook
├── merged_dataset_padi.csv                  # Dataset bersih siap pakai untuk Tableau
├── merged_dataset_padi_documentation.xlsx   # Kamus data & metadata sumber BPS
├── hasil_analisis_4A_python.xlsx            # Output tabel agregasi & ringkasan analisis Python
├── dashboard_padi.twb                       # Workbook Tableau (Calculated Fields & Dashboard)
├── generate_tableau.py                      # Skrip otomatis pembangun file dashboard_padi.twb
├── generate_readme.py                       # Skrip ekstraksi grafik & pembangun README.md
└── README.md                                # Dokumentasi utama repositori
```

### Langkah Reproduksi
1. Jalankan seluruh sel pada `AFL3_Topic4A_EDA_and_Analysis.ipynb` lalu tekan `Ctrl + S`.
2. Jalankan `python generate_tableau.py` untuk membangun ulang `dashboard_padi.twb`, lalu buka file tersebut di Tableau Desktop / Public.
3. Jalankan `python generate_readme.py` untuk memperbarui grafik di `assets/` dan dokumen `README.md`.