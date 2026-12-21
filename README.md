# NF-Fix — Sistem Helpdesk & Pelaporan Kerusakan Fasilitas Kampus

Proyek Akhir mata kuliah **Dasar-Dasar Pemrograman (DDP)** — Kelompok 4, Kelas TI-01, Program Studi Teknik Informatika, **STT Terpadu Nurul Fikri** (Dosen Pengampu: Pudy Prima, S.T., M.Kom.).

## Deskripsi

Selama ini laporan kerusakan fasilitas kampus (seperti proyektor mati, AC bocor, kursi rusak, dan Wi-Fi bermasalah) sering disampaikan secara lisan atau melalui chat pribadi sehingga rawan terlewat, tercatat ganda, dan pelapor tidak mengetahui progres penanganannya.

**NF-Fix** adalah aplikasi web sederhana berbasis **Python** dan **Streamlit** yang memisahkan antarmuka (`app.py`) dari logika program (`logika.py`). Aplikasi ini menyediakan 4 fitur utama:
1. Pengajuan & Klasifikasi Tiket	
2. Pencarian & Filter Laporan	
3. Pembaruan Status Petugas	
4. Dashboard Rekap & Estimasi Antrean	

## Tautan Aplikasi

- **Aplikasi Live (Streamlit Cloud):** `https://placeholder-nf-fix.streamlit.app` *(ganti setelah deploy)*
- **Repositori GitHub:** `https://github.com/placeholder/nf-fix-helpdesk` *(ganti sesuai repo publik)*


## Cara Pakai

### 1. Menjalankan secara Lokal

Pastikan Python 3 sudah terpasang, lalu jalankan perintah berikut di dalam folder proyek:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi akan terbuka otomatis di peramban (biasanya di `http://localhost:8501`). Tema terang diatur lewat `.streamlit/config.toml`.

### 2. Alur Penggunaan

- **Tab Buat Laporan:** Isi nama pelapor, kontak (No. HP/WA 10–13 digit angka), kategori (`IT`/`Sarpras`), lokasi ruangan, jumlah unit terdampak, dan deskripsi (minimal 10 karakter), lalu klik **Kirim Laporan**.
- **Tab Cek & Daftar Laporan:** Ketik kode tiket (misalnya `NF-0001`) untuk melihat detail dan timeline status. Di bagian bawah, gunakan filter kategori, status, dan lokasi atau klik **Reset**.
- **Tab Panel Petugas:** Masukkan PIN demo `nf1234`, pilih kode tiket dan status baru, lalu klik **Perbarui Status**. Gunakan tombol **Keluar Panel** untuk mengunci kembali.
- **Tab Dashboard:** Lihat rekap jumlah tiket per status, total estimasi jam antrean (rekursif), ringkasan prioritas, dan daftar lokasi unik.

## Pembagian Tugas Kelompok 4

| No | Nama Anggota | NIM | Peran | Fungsi / Class yang Ditanggung |
| :-: | --- | --- | --- | --- |
| 1 | Afnan Hanif Khoiruddin | 0110226168 | Pengembang Logika | `Tiket`, `TiketIT`, `TiketSarpras`, `buat_tiket()`, `waktu_sekarang()` |
| 2 | Razip Adi Pratama | 0110226095 | Analis dan Perancang | `validasi_input()`, `tentukan_prioritas()` |
| 3 | Nadia Ayu Putri Saktya | 0110226137 | Pengembang Antarmuka dan Deploy | `cari_tiket()`, `filter_tiket()`, `daftar_lokasi_unik()`, tampilan `app.py`, dan deploy |
| 4 | Mohamad Rizki Pratama | 0110226014 | Penguji dan Dokumentasi | `ubah_status_tiket()`, `hitung_rekap_status()`, `hitung_estimasi_antrean()`, `buat_data_awal()`, `README.md`, dan pengujian |
