# Analisis Ketahanan & Produksi Padi Nasional Indonesia (2021–2025)

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tableau](https://img.shields.io/badge/Tableau-Desktop%20%2F%20Public-E97627?logo=tableau&logoColor=white)](https://public.tableau.com/)
[![Data Source](https://img.shields.io/badge/Sumber%20Data-BPS%20Indonesia%20(2021--2025)-2E7D32)](https://www.bps.go.id/)

Pipeline *end-to-end* Business Intelligence menggunakan data resmi **Badan Pusat Statistik (BPS)** untuk mendukung pengambilan keputusan strategis **Head of Food Availability — Badan Pangan Nasional (Bapanas)**.

> **Integrasi Tableau Tersedia di Repositori Ini:** Gunakan file Tableau Data Source **`Padi_BPS_2021_2025.tds`** (lengkap dengan seluruh *Calculated Fields* & *Geographic Roles* siap pakai) dan ikuti panduan lengkap pembuatan visualisasi Q1–Q4 pada **[`TABLEAU_TUTORIAL.md`](TABLEAU_TUTORIAL.md)**.

---

## Ringkasan Eksekutif (*Executive Summary*)
- **Kinerja Produksi Tahun 2025:** Produksi padi nasional mencapai **60.21 juta ton GKG** (**+13.29% YoY**) dengan produktivitas agregat **53.18 kuintal/ha**.
- **Konsentrasi Geografis Tinggi:** Pulau Jawa menyumbang **55.19%** total produksi padi nasional sepanjang 2021–2025.
- **Deliverable Lengkap:** Mencakup notebook analisis (`AFL3_Topic4A_EDA_and_Analysis.ipynb`), dataset bersih (`merged_dataset_padi.csv`), laporan Excel (`hasil_analisis_4A_python.xlsx`), sumber data Tableau (`Padi_BPS_2021_2025.tds`), serta panduan visualisasi (`TABLEAU_TUTORIAL.md`).

---

## 1. Hasil Analisis Kuantitatif (Q1–Q4)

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

## 2. Visualisasi Tableau & Python EDA

### A. Sumber Data & Panduan Dashboard Tableau
- **File Data Source:** `Padi_BPS_2021_2025.tds` (dihasilkan otomatis oleh `generate_tableau.py` dari `merged_dataset_padi.csv`).
- **Panduan Langkah demi Langkah:** Baca **[`TABLEAU_TUTORIAL.md`](TABLEAU_TUTORIAL.md)** untuk membangun 4 *worksheet* (Q1–Q4) dan `Executive_Dashboard_Padi`.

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

## 3. Struktur Repositori & Panduan Menjalankan
```text
ALP-BI/
├── assets/                                  # Grafik hasil ekstraksi Python & screenshot Tableau
├── AFL3_Topic4A_EDA_and_Analysis.ipynb      # Notebook utama pembersihan data, EDA & statistik
├── create_ipynb.py                          # Skrip generator struktur notebook
├── merged_dataset_padi.csv                  # Dataset bersih siap pakai untuk Tableau
├── merged_dataset_padi_documentation.xlsx   # Kamus data & metadata sumber BPS
├── hasil_analisis_4A_python.xlsx            # Output tabel agregasi & ringkasan analisis Python
├── Padi_BPS_2021_2025.tds                   # Tableau Data Source siap pakai (Calculated Fields)
├── generate_tableau.py                      # Skrip pembangun file Padi_BPS_2021_2025.tds
├── generate_tableau_tutorial.py             # Skrip pembuat panduan TABLEAU_TUTORIAL.md
├── generate_readme.py                       # Skrip ekstraksi grafik & pembangun README.md
├── TABLEAU_TUTORIAL.md                      # Tutorial pembuatan visualisasi & dashboard Tableau
└── README.md                                # Dokumentasi utama repositori
```

### Langkah Reproduksi
1. Jalankan seluruh sel pada `AFL3_Topic4A_EDA_and_Analysis.ipynb` lalu tekan `Ctrl + S`.
2. Jalankan `python generate_tableau.py` untuk menghasilkan `Padi_BPS_2021_2025.tds`, lalu ikuti panduan di `TABLEAU_TUTORIAL.md`.
3. Jalankan `python generate_tableau_tutorial.py` dan `python generate_readme.py` untuk memperbarui seluruh dokumentasi.