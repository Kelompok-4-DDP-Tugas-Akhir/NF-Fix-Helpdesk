"""Antarmuka web Streamlit untuk aplikasi NF-Fix (Kelompok 4 DDP STT-NF)."""

import os
import streamlit as st
from logika import (
    DAFTAR_STATUS,
    buat_data_awal,
    buat_tiket,
    cari_tiket,
    daftar_lokasi_unik,
    filter_tiket,
    hitung_estimasi_antrean,
    hitung_rekap_status,
    ubah_status_tiket,
    validasi_input,
)

# PIN sederhana untuk membuka panel petugas (khusus demo tugas kuliah)
PIN_PETUGAS = "nf1234"


def muat_css():
    """Membaca file style.css dan menerapkannya ke halaman Streamlit."""
    jalur_css = os.path.join(os.path.dirname(__file__), "style.css")
    with open(jalur_css, "r", encoding="utf-8") as berkas:
        st.markdown("<style>" + berkas.read() + "</style>", unsafe_allow_html=True)


def tampil_banner():
    """Mengembalikan HTML banner header utama bertema biru kampus STT-NF."""
    return (
        '<div class="banner-nffix">'
        "<h1>🛠️ NF-Fix Helpdesk</h1>"
        "<p>Laporkan kerusakan fasilitas kampus, pantau progresnya dengan kode tiket. "
        "STT Terpadu Nurul Fikri</p>"
        "</div>"
    )


def badge_status(status):
    """Mengembalikan HTML badge berwarna sesuai status tiket."""
    peta_kelas = {"Menunggu": "badge-menunggu", "Diproses": "badge-diproses", "Selesai": "badge-selesai"}
    kelas = peta_kelas.get(status, "badge-diproses")
    return '<span class="badge ' + kelas + '">' + status + "</span>"


def badge_prioritas(prioritas):
    """Mengembalikan HTML badge berwarna sesuai tingkat prioritas tiket."""
    peta_kelas = {"Tinggi": "badge-tinggi", "Sedang": "badge-sedang", "Rendah": "badge-rendah"}
    kelas = peta_kelas.get(prioritas, "badge-rendah")
    return '<span class="badge ' + kelas + '">' + prioritas + "</span>"


def inisialisasi_sesi():
    """Menyiapkan data awal di st.session_state agar bertahan selama sesi."""
    if "daftar_tiket" not in st.session_state:
        st.session_state.daftar_tiket = buat_data_awal()
    if "nomor_terakhir" not in st.session_state:
        st.session_state.nomor_terakhir = len(st.session_state.daftar_tiket)
    if "petugas_masuk" not in st.session_state:
        st.session_state.petugas_masuk = False
    if "filter_kategori" not in st.session_state:
        st.session_state.filter_kategori = "Semua"
    if "filter_status" not in st.session_state:
        st.session_state.filter_status = "Semua"
    if "filter_lokasi" not in st.session_state:
        st.session_state.filter_lokasi = "Semua"


def reset_filter():
    """Mengembalikan semua pilihan filter laporan ke nilai Semua."""
    st.session_state.filter_kategori = "Semua"
    st.session_state.filter_status = "Semua"
    st.session_state.filter_lokasi = "Semua"


def label_status(status):
    """Memberi penanda emoji singkat sesuai status tiket untuk sel tabel."""
    penanda = {"Menunggu": "🟡 ", "Diproses": "🔵 ", "Selesai": "🟢 "}
    return penanda.get(status, "") + status


def tampilkan_timeline(tiket):
    """Menampilkan tahapan status Laporan masuk -> Diproses -> Selesai beserta waktunya."""
    waktu_tahap = {}
    for status_item, waktu_item in tiket.riwayat:
        waktu_tahap[status_item] = waktu_item
    tahapan = [("Menunggu", "1. Laporan Masuk"), ("Diproses", "2. Diproses"), ("Selesai", "3. Selesai")]
    kolom = st.columns(3)
    for indeks in range(len(tahapan)):
        kunci, judul = tahapan[indeks]
        if kunci in waktu_tahap:
            isi = "✅ <b>" + judul + "</b><br>" + waktu_tahap[kunci] + " WIB"
        else:
            isi = "⏳ <b>" + judul + "</b><br>Belum tercatat"
        kolom[indeks].markdown('<div class="kartu-putih">' + isi + "</div>", unsafe_allow_html=True)
    st.write("**Riwayat Lengkap:**")
    for status_item, waktu_item in tiket.riwayat:
        st.write("- " + label_status(status_item) + " — " + waktu_item + " WIB")


def tampilkan_detail_tiket(tiket):
    """Menampilkan kartu detail tiket lengkap dengan badge status dan timeline."""
    header_html = (
        '<div class="kartu-putih">'
        "<b>Kode Tiket: " + tiket.kode + "</b>"
        + badge_status(tiket.status)
        + badge_prioritas(tiket.prioritas)
        + "</div>"
    )
    st.markdown(header_html, unsafe_allow_html=True)
    kiri, kanan = st.columns(2)
    with kiri:
        st.write("**Kategori:** " + tiket.kategori)
        st.write("**Estimasi Perbaikan:** " + str(tiket.estimasi_jam()) + " jam")
        st.write("**Jumlah Unit:** " + str(tiket.jumlah_unit))
    with kanan:
        st.write("**Pelapor:** " + tiket.nama_pelapor)
        st.write("**Kontak:** " + tiket.kontak)
        st.write("**Lokasi:** " + tiket.lokasi)
        st.write("**Waktu Lapor:** " + tiket.waktu_lapor + " WIB")
    st.write("**Deskripsi Kerusakan:** " + tiket.deskripsi)
    tampilkan_timeline(tiket)


def tampilkan_tab_laporan():
    """Menampilkan formulir pengajuan laporan kerusakan dalam kartu putih."""
    st.subheader("📝 Ajukan Laporan Kerusakan")
    with st.form("form_laporan", clear_on_submit=False):
        kiri, kanan = st.columns(2)
        nama = kiri.text_input("Nama Pelapor", placeholder="Contoh: Budi Santoso")
        kontak = kanan.text_input("Kontak (No. HP/WA)", placeholder="Contoh: 081234567890")
        kategori = kiri.selectbox("Kategori Fasilitas", ["IT", "Sarpras"])
        lokasi = kanan.text_input("Lokasi Ruangan", placeholder="Contoh: Lab Komputer 1")
        jumlah_unit = kiri.number_input("Jumlah Unit Terdampak", min_value=1, max_value=50, value=1, step=1)
        deskripsi = st.text_area("Deskripsi Kerusakan", placeholder="Jelaskan kerusakan minimal 10 karakter...")
        kirim = st.form_submit_button("Kirim Laporan", type="primary")
    if kirim:
        proses_kirim_laporan(kategori, nama, kontak, lokasi, deskripsi, jumlah_unit)


def proses_kirim_laporan(kategori, nama, kontak, lokasi, deskripsi, jumlah_unit):
    """Memvalidasi form lalu menyimpan tiket baru ke st.session_state."""
    daftar_error = validasi_input(nama, kontak, lokasi, deskripsi)
    if len(daftar_error) > 0:
        for pesan in daftar_error:
            st.error(pesan)
        return
    nomor_baru = st.session_state.nomor_terakhir + 1
    tiket_baru = buat_tiket(kategori, nomor_baru, nama, kontak, lokasi, deskripsi, jumlah_unit)
    st.session_state.nomor_terakhir = nomor_baru
    st.session_state.daftar_tiket.append(tiket_baru)
    st.success("Laporan berhasil dikirim! Simpan kode tiket berikut untuk memantau status.")
    kolom = st.columns(3)
    kolom[0].metric("Kode Tiket", tiket_baru.kode)
    kolom[1].metric("Prioritas", tiket_baru.prioritas)
    kolom[2].metric("Estimasi Perbaikan", str(tiket_baru.estimasi_jam()) + " jam")


def tampilkan_pencarian():
    """Menampilkan fitur pencarian tiket berdasarkan kode beserta detail dan riwayat."""
    st.subheader("🔍 Cek Status Tiket")
    col_input, col_tombol = st.columns([4, 1])
    kode_cari = col_input.text_input("Kode Tiket", placeholder="Contoh: NF-0001")
    with col_tombol:
        st.write("")
        st.write("")
        tombol_cari = st.button("Cari Tiket", type="primary")
    if tombol_cari and kode_cari.strip() == "":
        st.warning("Masukkan kode tiket terlebih dahulu.")
    elif kode_cari.strip() != "":
        tiket = cari_tiket(st.session_state.daftar_tiket, kode_cari)
        if tiket is None:
            st.error("Tiket dengan kode '" + kode_cari.strip() + "' tidak ditemukan.")
        else:
            tampilkan_detail_tiket(tiket)


def tampilkan_daftar_laporan():
    """Menampilkan tabel Data Pengaduan lengkap dengan filter dan tombol Reset."""
    st.subheader("📋 Data Pengaduan")
    opsi_lokasi = ["Semua"] + daftar_lokasi_unik(st.session_state.daftar_tiket)
    if st.session_state.filter_lokasi not in opsi_lokasi:
        st.session_state.filter_lokasi = "Semua"
    c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
    kat = c1.selectbox("Filter Kategori", ["Semua", "IT", "Sarpras"], key="filter_kategori")
    stat = c2.selectbox("Filter Status", ["Semua"] + list(DAFTAR_STATUS), key="filter_status")
    lok = c3.selectbox("Filter Lokasi", opsi_lokasi, key="filter_lokasi")
    with c4:
        st.write("")
        st.write("")
        st.button("Reset", on_click=reset_filter, type="secondary")
    hasil = filter_tiket(st.session_state.daftar_tiket, kat, stat, lok)
    baris = buat_baris_tabel(hasil)
    if len(baris) == 0:
        st.info("Tidak ada laporan yang cocok dengan filter yang dipilih.")
    else:
        st.caption("Menampilkan " + str(len(baris)) + " laporan.")
        st.dataframe(baris, hide_index=True)


def buat_baris_tabel(daftar_tiket):
    """Menyusun list of dict bernomor urut untuk ditampilkan pada tabel laporan."""
    baris = []
    for indeks in range(len(daftar_tiket)):
        data = daftar_tiket[indeks].ke_dict()
        baris.append({
            "No": indeks + 1,
            "Kode": data["Kode"],
            "Tanggal": data["Tanggal"],
            "Kategori": data["Kategori"],
            "Lokasi": data["Lokasi"],
            "Pelapor": data["Pelapor"],
            "Deskripsi": data["Deskripsi"],
            "Prioritas": data["Prioritas"],
            "Estimasi (Jam)": data["Estimasi (Jam)"],
            "Status": label_status(data["Status"]),
        })
    return baris


def tampilkan_tab_petugas():
    """Menampilkan halaman pembaruan status tiket yang dilindungi PIN sederhana."""
    if not st.session_state.petugas_masuk:
        st.subheader("🔒 Masuk Panel Petugas")
        st.caption("Masukkan PIN petugas untuk memperbarui status laporan.")
        pin = st.text_input("PIN Petugas", type="password", placeholder="Masukkan PIN")
        if st.button("Masuk", type="primary"):
            if pin == PIN_PETUGAS:
                st.session_state.petugas_masuk = True
                st.rerun()
            else:
                st.error("PIN petugas salah. Silakan coba lagi.")
        return
    tampilkan_form_ubah_status()


def tampilkan_form_ubah_status():
    """Menampilkan kontrol pembaruan status tiket setelah petugas memasukkan PIN benar."""
    col_judul, col_keluar = st.columns([4, 1])
    col_judul.subheader("🛠️ Pembaruan Status Tiket")
    if col_keluar.button("Keluar Panel", type="secondary"):
        st.session_state.petugas_masuk = False
        st.rerun()
    daftar_kode = []
    for tiket in st.session_state.daftar_tiket:
        daftar_kode.append(tiket.kode)
    kiri, kanan = st.columns(2)
    kode_pilihan = kiri.selectbox("Pilih Kode Tiket", daftar_kode)
    status_baru = kanan.selectbox("Status Baru", list(DAFTAR_STATUS))
    if st.button("Perbarui Status", type="primary"):
        berhasil, pesan = ubah_status_tiket(st.session_state.daftar_tiket, kode_pilihan, status_baru)
        if berhasil:
            st.success(pesan)
        else:
            st.warning(pesan)
    tiket_aktif = cari_tiket(st.session_state.daftar_tiket, kode_pilihan)
    if tiket_aktif is not None:
        tampilkan_detail_tiket(tiket_aktif)


def tampilkan_tab_dashboard():
    """Menampilkan ringkasan statistik, estimasi antrean rekursif, dan lokasi unik."""
    st.subheader("📊 Dashboard Rekap")
    daftar = st.session_state.daftar_tiket
    rekap_status = hitung_rekap_status(daftar)
    kolom = st.columns(4)
    kolom[0].metric("Total Tiket", len(daftar))
    kolom[1].metric("🟡 Menunggu", rekap_status["Menunggu"])
    kolom[2].metric("🔵 Diproses", rekap_status["Diproses"])
    kolom[3].metric("🟢 Selesai", rekap_status["Selesai"])
    daftar_menunggu = []
    for tiket in daftar:
        if tiket.status == "Menunggu":
            daftar_menunggu.append(tiket)
    total_antrean = hitung_estimasi_antrean(daftar_menunggu)
    st.metric("Total Estimasi Antrean (Menunggu)", str(total_antrean) + " jam")
    st.caption("Dihitung secara rekursif dari seluruh tiket berstatus Menunggu.")
    tampilkan_tabel_ringkasan(daftar)


def tampilkan_tabel_ringkasan(daftar):
    """Menampilkan tabel jumlah tiket per prioritas dan daftar lokasi unik."""
    rekap_prioritas = {"Tinggi": 0, "Sedang": 0, "Rendah": 0}
    for tiket in daftar:
        if tiket.prioritas in rekap_prioritas:
            rekap_prioritas[tiket.prioritas] = rekap_prioritas[tiket.prioritas] + 1
    tabel_prioritas = []
    for tingkat in ("Tinggi", "Sedang", "Rendah"):
        tabel_prioritas.append({"Prioritas": tingkat, "Jumlah Tiket": rekap_prioritas[tingkat]})
    lokasi_unik = daftar_lokasi_unik(daftar)
    tabel_lokasi = []
    for indeks in range(len(lokasi_unik)):
        tabel_lokasi.append({"No": indeks + 1, "Lokasi": lokasi_unik[indeks]})
    kiri, kanan = st.columns(2)
    kiri.write("**Ringkasan per Prioritas**")
    kiri.table(tabel_prioritas, hide_index=True)
    kanan.write("**Daftar Lokasi Unik (" + str(len(lokasi_unik)) + " lokasi)**")
    kanan.table(tabel_lokasi, hide_index=True)


def main():
    """Fungsi utama untuk mengatur halaman, banner, tab, dan footer aplikasi NF-Fix."""
    st.set_page_config(page_title="NF-Fix | Helpdesk Fasilitas Kampus", layout="wide")
    muat_css()
    inisialisasi_sesi()
    st.markdown(tampil_banner(), unsafe_allow_html=True)
    tab1, tab2, tab3, tab4 = st.tabs(["Buat Laporan", "Cek & Daftar Laporan", "Panel Petugas", "Dashboard"])
    with tab1:
        tampilkan_tab_laporan()
    with tab2:
        tampilkan_pencarian()
        st.divider()
        tampilkan_daftar_laporan()
    with tab3:
        tampilkan_tab_petugas()
    with tab4:
        tampilkan_tab_dashboard()
    st.markdown('<div class="footer-nffix">NF-Fix - Proyek Akhir DDP Kelompok 4 - STT Terpadu Nurul Fikri</div>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
