# Analisis Ketahanan & Produksi Padi Nasional Indonesia (2021–2025)

Pipeline *end-to-end* Business Intelligence menggunakan data resmi **Badan Pusat Statistik (BPS)** untuk mendukung pengambilan keputusan **Head of Food Availability — Badan Pangan Nasional (Bapanas)**.

## Ringkasan Eksekutif
- **Konsentrasi Geografis Tinggi:** Pulau Jawa menyumbang **55.19%** total produksi padi nasional (2021–2025).
- **Dataset Terintegrasi:** `merged_dataset_padi.csv` (182 baris, 22 kolom) dengan flag pemekaran 4 DOB Papua (2023) dan pembobotan rasio agregat.

## 1. Tren Produksi Nasional 2021–2025 (Q1)
| Tahun | Luas Panen (Juta Ha) | Produksi GKG (Juta Ton) | Produktivitas (ku/ha) | YoY |
| :---: | :---: | :---: | :---: | :---: |
| 2021 | 10.41 | 54.42 | 52.26 | - |
| 2022 | 10.45 | 54.75 | 52.38 | +0.61% |
| 2023 | 10.21 | 53.98 | 52.85 | -1.40% |
| 2024 | 10.05 | 53.14 | 52.90 | -1.55% |
| 2025 | 11.32 | 60.21 | 53.18 | +13.29% |

## 2. Kontribusi Menurut Pulau (Q2)
| Pulau | Total Luas (Juta Ha) | Total Produksi (Juta Ton) | Produktivitas (ku/ha) | Pangsa |
| :--- | :---: | :---: | :---: | :---: |
| Jawa | 27.08 | 152.60 | 56.36 | 55.19% |
| Sumatera | 11.29 | 58.86 | 52.14 | 21.29% |
| Sulawesi | 7.39 | 36.61 | 49.56 | 13.24% |
| Bali & Nusa Tenggara | 2.89 | 14.70 | 50.90 | 5.32% |
| Kalimantan | 3.32 | 11.73 | 35.28 | 4.24% |
| Papua | 0.32 | 1.39 | 43.44 | 0.50% |
| Maluku | 0.16 | 0.62 | 38.31 | 0.22% |

## 3. Top 5 Provinsi Produsen Terbesar (Q3)
| Rank | Provinsi | Pulau | Total Produksi (Juta Ton) | Produktivitas (ku/ha) | Pangsa |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | 35 | Jawa | 48.74 | 56.69 | 17.63% |
| 2 | 32 | Jawa | 46.54 | 57.59 | 16.83% |
| 3 | 33 | Jawa | 46.25 | 56.01 | 16.73% |
| 4 | 73 | Sulawesi | 25.61 | 51.39 | 9.26% |
| 5 | 16 | Sumatera | 14.70 | 55.02 | 5.32% |

## 4. Produksi per Kapita Tahun 2025 (Q4)
### Top 5 Provinsi Surplus Tertinggi
| Rank | Provinsi | Pulau | Produksi per Kapita (kg/jiwa) | Status |
| :---: | :--- | :--- | :---: | :--- |

### 5 Provinsi Defisit / Terendah
| Rank | Provinsi | Pulau | Produksi per Kapita (kg/jiwa) | Status |
| :---: | :--- | :--- | :---: | :--- |

## 5. Visualisasi Dashboard Tableau & Python EDA
### Dashboard Interaktif Tableau (`dashboard_padi.twb`)
![Dashboard Tableau](assets/tableau_dashboard.png)

### Grafik Eksplorasi Data (`AFL3_Topic4A_EDA_and_Analysis.ipynb`)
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

## 6. Cara Menjalankan Ulang
1. Jalankan seluruh sel `AFL3_Topic4A_EDA_and_Analysis.ipynb` lalu tekan `Ctrl+S`.
2. Jalankan `python generate_tableau.py` untuk membangun `dashboard_padi.twb`.
3. Jalankan `python generate_readme.py` untuk memperbarui grafik dan `README.md`.