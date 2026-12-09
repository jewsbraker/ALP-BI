# Panduan Lengkap Tableau dari Nol (`Padi_BPS_2021_2025.tds`)

Panduan ini disusun khusus untuk pengguna pemula yang belum pernah mengoperasikan Tableau. Setiap langkah menjelaskan **letak tombol, arah drag-and-drop, serta cara mengatasi error umum** hingga menghasilkan Dashboard siap kumpul (`.twbx`).

---

## Pengenalan Area Kerja Tableau
- **Panel Kiri (Sidebar Data):** Berisi daftar kolom dataset. Bagian atas (ikon `Abc` biru) adalah **Dimensions** (kategori/teks/waktu), sedangkan bagian bawah (ikon `#` hijau) adalah **Measures** (angka yang bisa dijumlahkan/dihitung).
- **Rak Atas (`Columns` & `Rows`):** Area tempat meletakkan kolom untuk membentuk sumbu X (`Columns` = mendatar) dan sumbu Y (`Rows` = tegak).
- **Panel Tengah (`Marks`):** Berisi kotak **Color** (warna), **Size** (ukuran), **Label** (teks angka di grafik), dan **Detail**.
- **Bar Paling Bawah:** Tempat berpindah antar-halaman (*Sheet*), membuat halaman grafik baru (ikon kotak dengan tanda `+`), dan membuat Dashboard (ikon kotak terbagi 4 dengan tanda `+`).

---

## Tahap 1: Membuka File & Memperbaiki 2 Rumus Error (`!`)
1. Klik dua kali file **`Padi_BPS_2021_2025.tds`** di folder proyek Anda (pastikan satu folder dengan `merged_dataset_padi.csv`).
2. Jika muncul jendela pencarian file, pilih **`merged_dataset_padi.csv`**, lalu klik tab **`Sheet 1`** di pojok kiri bawah.
3. Di panel kiri, perbaiki dua field yang memiliki tanda seru merah (`!`):
   - **Perbaiki `Status Pemekaran Papua`:** Klik kanan field tersebut > pilih **Edit...** > ganti isinya dengan:
     ```text
     IF STR([prov_komparabel]) = "True" THEN "Komparabel (2021-2025)" ELSE "DOB Papua (Mulai 2023)" END
     ```
     Klik **OK**.
   - **Perbaiki `Produksi per Kapita Agregat (kg/jiwa)`:** Klik kanan field tersebut > pilih **Edit...** > ganti isinya dengan:
     ```text
     SUM(IIF(STR([per_kapita_valid]) = "True", [produksi_padi_ton], NULL)) * 1000 / SUM(IIF(STR([per_kapita_valid]) = "True", [penduduk_jiwa], NULL))
     ```
     Klik **OK**.
4. **Rapikan Tipe Data Tahun:** Di panel kiri, cari **`tahun`** (di bagian atas), klik kanan > pilih **Convert to Discrete** (pastikan ikonnya berwarna biru).

---

## Tahap 2: Membuat 4 Grafik Utama (Q1–Q4)

### Grafik 1: `Q1_Tren_Produksi_Nasional` (Perbandingan Tren Produksi & Produktivitas)
1. Klik kanan tab **`Sheet 1`** di pojok kiri bawah > pilih **Rename** > ketik **`Q1_Tren_Produksi_Nasional`** lalu tekan Enter.
2. Tarik (drag) **`tahun`** dari panel kiri dan lepaskan ke kotak **`Columns`** di bagian atas.
3. Tarik **`Produksi (Juta Ton)`** dari panel kiri ke kotak **`Rows`**.
4. Tarik **`Produktivitas Agregat (ku/ha)`** ke sebelah kanan kapsul `AGG(Produksi (Juta Ton))` di dalam kotak **`Rows`**.
5. **Menggabungkan Dua Grafik (Dual Axis):** Klik kanan **kapsul kedua (yang paling kanan)** yaitu **`AGG(Produktivitas Agregat (ku/ha))`** di rak `Rows` > pilih **Dual Axis** di menu paling bawah. *(Catatan: Jangan klik kanan kapsul pertama karena opsi Dual Axis hanya muncul pada kapsul kedua)*.
6. **Menampilkan Angka di Garis:** Pada panel **Marks**, klik tulisan **`All`**, lalu tarik **`Produksi (Juta Ton)`** dari panel kiri ke atas kotak **`Label`**.

### Grafik 2: `Q2_Kontribusi_Pulau` (Diagram Batang Peringkat Pulau)
1. Klik ikon **New Worksheet** di bar bawah (ikon kotak kecil bertanda `+` di sebelah kanan tab `Q1_Tren_Produksi_Nasional`), lalu ubah namanya menjadi **`Q2_Kontribusi_Pulau`**.
2. Tarik **`Produksi (Juta Ton)`** ke kotak **`Columns`**.
3. Tarik **`kelompok_pulau`** ke kotak **`Rows`**.
4. **Mengurutkan dari Terbesar:** Lihat toolbar ikon di bagian atas layar, klik ikon **Sort Descending** (ikon batang menurun dengan huruf Z ke A) agar Pulau Jawa berada di urutan teratas.
5. **Menampilkan Persentase Pangsa:** Tarik **`Produksi (Juta Ton)`** dari panel kiri ke kotak **`Label`** di panel Marks. Lalu klik kanan kapsul hijau bertuliskan `T` di panel Marks > pilih **Quick Table Calculation > Percent of Total**.

### Grafik 3: `Q3_Peta_Produksi_Provinsi` (Peta Sebaran Produksi per Provinsi)
1. Klik ikon **New Worksheet** di bar bawah, lalu ubah namanya menjadi **`Q3_Peta_Produksi_Provinsi`**.
2. Di panel kiri, pastikan **`provinsi`** memiliki ikon bola dunia kecil. Jika belum, klik kanan `provinsi` > **Geographic Role > State/Province**.
3. Klik dua kali (**double-click**) **`provinsi`** — Tableau akan otomatis memunculkan kanvas peta Indonesia.
4. Tarik **`Produksi (Juta Ton)`** ke kotak **`Color`** di panel Marks (warna provinsi dengan produksi tertinggi otomatis menjadi lebih pekat).
5. Di pojok kanan atas, klik tulisan **`Show Me`**, lalu klik gambar peta penuh (**Filled Map**, baris ke-2 kolom ke-2) agar seluruh area provinsi terwarnai penuh.

### Grafik 4: `Q4_Produksi_Per_Kapita` (Perbandingan Surplus vs Defisit Tahun 2025)
1. Klik ikon **New Worksheet** di bar bawah, lalu ubah namanya menjadi **`Q4_Produksi_Per_Kapita`**.
2. **Filter Khusus Tahun 2025:** Tarik **`tahun`** dari panel kiri dan lepaskan ke kotak **`Filters`** (di atas panel Marks). Pada jendela yang muncul, centang hanya **`2025`** lalu klik **OK**.
3. Tarik **`Produksi per Kapita (kg/jiwa)`** ke kotak **`Columns`**, dan **`provinsi`** ke kotak **`Rows`**.
4. Klik ikon **Sort Descending** di toolbar atas agar provinsi dengan surplus per kapita tertinggi berada di paling atas.
5. Tarik **`Produksi per Kapita (kg/jiwa)`** ke kotak **`Color`** di panel Marks untuk membedakan gradasi warna provinsi surplus dan defisit.

---

## Tahap 3: Menggabungkan ke Dashboard & Menyimpan File Akhir
1. Klik ikon **New Dashboard** di bar paling bawah (ikon kotak grid 4 bagian bertanda `+` di sebelah ikon New Worksheet), lalu ubah namanya menjadi **`Executive_Dashboard_Padi`**.
2. Di panel kiri bawah bagian **Size**, klik tulisan `Desktop Browser (1000 x 800)` > ubah menjadi **Automatic** agar dashboard menyesuaikan ukuran layar penuh.
3. Di panel kiri bagian **Sheets**, klik dua kali (**double-click**) secara berurutan: **`Q1_Tren_Produksi_Nasional`**, **`Q2_Kontribusi_Pulau`**, **`Q3_Peta_Produksi_Provinsi`**, dan **`Q4_Produksi_Per_Kapita`**.
4. **Mengaktifkan Interaktivitas Klik:** Klik grafik peta (`Q3_Peta_Produksi_Provinsi`) di kanvas dashboard, lalu klik ikon **corong kecil (`Use as Filter`)** di pojok kanan atas bingkai peta tersebut. Sekarang saat satu provinsi di peta diklik, grafik lainnya otomatis terfilter.
5. **Ekspor Gambar untuk GitHub:** Klik menu atas **Dashboard > Export Image...**, simpan ke dalam folder `assets/` dengan nama **`tableau_dashboard.png`**.
6. **Simpan Workbook Final (`.twbx`):** Klik menu atas **File > Save As...**, pada kolom *Save as type* pilih **Tableau Packaged Workbook (`*.twbx`)**, beri nama **`dashboard_padi.twbx`** lalu klik **Save**.