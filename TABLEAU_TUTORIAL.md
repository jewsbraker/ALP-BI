# Panduan Pembuatan Dashboard Tableau (`Padi_BPS_2021_2025.tds`)

Dokumen ini berisi panduan langkah demi langkah untuk membangun visualisasi interaktif **Ketahanan & Produksi Padi Nasional Indonesia (2021–2025)** di **Tableau Desktop** maupun **Tableau Public** menggunakan file sumber data siap pakai **`Padi_BPS_2021_2025.tds`**.

---

## 1. Membuka Sumber Data (`Padi_BPS_2021_2025.tds`)
1. Pastikan file **`Padi_BPS_2021_2025.tds`** dan **`merged_dataset_padi.csv`** berada di folder yang sama (`BI_AFL3-ALP/`).
2. Buka **Tableau Desktop / Tableau Public**, lalu klik dua kali file **`Padi_BPS_2021_2025.tds`** (atau pilih menu **File > Open...**).
3. Jika Tableau meminta lokasi file CSV saat pertama kali dibuka, arahkan ke **`merged_dataset_padi.csv`**, lalu klik tab **Sheet 1** di pojok kiri bawah.

---

## 2. Verifikasi Tipe Data & Calculated Fields di Sidebar Kiri
Sebelum menarik grafik ke kanvas, pastikan pengaturan kolom di panel **Data** (sebelah kiri) sudah sesuai:
- **Konversi `kode_prov` ke Dimension:** Klik kanan `kode_prov` (dan `kode_prov_komparabel` jika ada) > pilih **Convert to Dimension** agar kode wilayah tidak ikut dijumlahkan.
- **Konversi `tahun` ke Discrete:** Pastikan `tahun` berada di bagian atas (Dimensions) dan berwarna biru (**Convert to Discrete**) agar sumbu grafik tampil bulat (`2021`, `2022`, `2023`, `2024`, `2025`).
- **Verifikasi Calculated Fields:** Pastikan kelima rumus agregasi berbobot berikut tersedia di panel Measures/Dimensions:
  - `Produksi (Juta Ton)`: `SUM([produksi_padi_ton]) / 1000000`
  - `Luas Panen (Juta Ha)`: `SUM([luas_panen_ha]) / 1000000`
  - `Produktivitas Agregat (ku/ha)`: `(SUM([produksi_padi_ton]) * 10) / SUM([luas_panen_ha])`
  - `Produksi per Kapita (kg/jiwa)`: `SUM(IIF([per_kapita_valid] = "True", [produksi_padi_ton], NULL)) * 1000 / SUM(IIF([per_kapita_valid] = "True", [penduduk_jiwa], NULL))`
  - `Status Pemekaran Papua`: `IF [prov_komparabel] = "True" THEN "Komparabel (2021-2025)" ELSE "DOB Papua (Mulai 2023)" END`

---

## 3. Membuat 4 Visualisasi Utama (Q1–Q4)

### Sheet 1: `Q1_Tren_Produksi_Nasional` (Line Chart)
1. Ubah nama `Sheet 1` menjadi **`Q1_Tren_Produksi_Nasional`**.
2. Drag **`tahun`** ke rak **Columns**.
3. Drag **`Produksi (Juta Ton)`** ke rak **Rows**.
4. *(Opsional Dual-Axis)* Drag **`Produktivitas Agregat (ku/ha)`** ke sebelah kanan **`Produksi (Juta Ton)`** di rak **Rows**, klik kanan kapsulnya > pilih **Dual Axis** untuk membandingkan tren volume produksi vs produktivitas lahan.
5. Drag **`Produksi (Juta Ton)`** ke kartu **Label** di panel Marks agar nilai tiap tahun muncul langsung di titik garis.

### Sheet 2: `Q2_Kontribusi_Pulau` (Horizontal Bar Chart)
1. Buat worksheet baru (**New Worksheet**) dan beri nama **`Q2_Kontribusi_Pulau`**.
2. Drag **`Produksi (Juta Ton)`** ke rak **Columns**.
3. Drag **`kelompok_pulau`** ke rak **Rows**.
4. Klik ikon **Sort Descending** di toolbar atas agar pulau produsen terbesar (Jawa) berada di posisi paling atas.
5. Drag **`Produksi (Juta Ton)`** ke kartu **Label**, lalu klik kanan kapsul label tersebut > **Quick Table Calculation > Percent of Total** untuk menampilkan pangsa nasional (`%`).

### Sheet 3: `Q3_Peta_Produksi_Provinsi` (Symbol / Filled Map)
1. Buat worksheet baru dan beri nama **`Q3_Peta_Produksi_Provinsi`**.
2. *Double-click* **`provinsi`** (pastikan memiliki ikon bola dunia / Geographic Role *State/Province*).
3. Pada panel **Show Me** (pojok kanan atas), pilih tipe peta (**Filled Map** atau **Symbol Map**).
4. Drag **`Produksi (Juta Ton)`** ke kartu **Color** (dan **Size** jika memakai Symbol Map).
5. Drag **`Status Pemekaran Papua`** ke rak **Filters** jika ingin memfilter khusus 34 provinsi komparabel (2021–2025).

### Sheet 4: `Q4_Produksi_Per_Kapita` (Surplus vs Defisit Lokal)
1. Buat worksheet baru dan beri nama **`Q4_Produksi_Per_Kapita`**.
2. Drag **`tahun`** ke rak **Filters** dan centang hanya tahun **`2025`**.
3. Drag **`Produksi per Kapita (kg/jiwa)`** ke rak **Columns**, dan **`provinsi`** ke rak **Rows**.
4. Klik ikon **Sort Descending** di toolbar atas untuk melihat urutan provinsi dari surplus tertinggi hingga defisit terendah.
5. Drag **`Produksi per Kapita (kg/jiwa)`** ke kartu **Color** untuk memberi gradasi warna antara provinsi lumbung surplus dan provinsi defisit.

---

## 4. Menyusun Dashboard & Menyimpan Hasil Akhir
1. Klik ikon **New Dashboard** di bar bawah dan beri nama **`Executive_Dashboard_Padi`**.
2. Ubah pengaturan **Size** di panel kiri menjadi **Automatic** (atau **Fixed Size: Desktop Browser 1366 x 768**).
3. *Double-click* keempat sheet (**Q1**, **Q2**, **Q3**, **Q4**) secara berurutan agar tersusun rapi di kanvas dashboard.
4. Aktifkan filter interaktif: klik salah satu grafik di dashboard > klik ikon corong kecil (**Use as Filter**) di sudut kanan atas grafik tersebut.
5. **Ekspor Gambar untuk README GitHub:** Pilih menu **Dashboard > Export Image...**, simpan ke folder `assets/` dengan nama **`tableau_dashboard.png`**.
6. **Simpan Packaged Workbook:** Pilih menu **File > Save As...**, pilih format **Tableau Packaged Workbook (`*.twbx`)**, simpan sebagai **`dashboard_padi.twbx`** agar seluruh data CSV dan visualisasi tersimpan permanen dalam satu file.