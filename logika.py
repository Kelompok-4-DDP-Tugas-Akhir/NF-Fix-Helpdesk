"""Logika aplikasi NF-Fix untuk pengelolaan tiket kerusakan fasilitas kampus."""

from datetime import datetime, timedelta, timezone

# Konstanta durasi standar perbaikan per tingkat prioritas (dalam jam)
DURASI_STANDAR = {"Tinggi": 2, "Rendah": 24, "Sedang": 6}

# Daftar status tiket yang diizinkan (tuple agar tidak berubah)
DAFTAR_STATUS = ("Menunggu", "Diproses", "Selesai")

# Kata kunci kerusakan mendesak untuk penentuan prioritas Tinggi
KATA_URGENT = ("mati", "tidak menyala", "tidak bisa", "bocor", "korslet", "pecah")


def waktu_sekarang():
    """Mengembalikan waktu saat ini dalam WIB (UTC+7) berformat YYYY-MM-DD HH:MM."""
    zona_wib = timezone(timedelta(hours=7))
    return datetime.now(zona_wib).strftime("%Y-%m-%d %H:%M")


class Tiket:
    """Class induk yang merepresentasikan satu laporan kerusakan fasilitas kampus."""

    def __init__(self, kode, nama_pelapor, kontak, lokasi, deskripsi, jumlah_unit, prioritas, status="Menunggu", waktu_lapor=None):
        """Inisialisasi atribut tiket dan mencatat status awal ke riwayat."""
        self.kode = kode
        self.nama_pelapor = nama_pelapor
        self.kontak = kontak
        self.lokasi = lokasi
        self.deskripsi = deskripsi
        # Pastikan jumlah unit berupa angka bulat minimal 1
        try:
            self.jumlah_unit = max(1, int(jumlah_unit))
        except (ValueError, TypeError):
            self.jumlah_unit = 1
        self.prioritas = prioritas
        self.status = status
        self.kategori = "Umum"
        # Jika waktu_lapor tidak dikirim, gunakan waktu WIB saat ini
        self.waktu_lapor = waktu_lapor if waktu_lapor else waktu_sekarang()
        # Riwayat disimpan sebagai list berisi tuple (status, waktu)
        self.riwayat = [(self.status, self.waktu_lapor)]

    def estimasi_jam(self):
        """Menghitung estimasi jam perbaikan dasar berdasarkan prioritas dan jumlah unit."""
        durasi_dasar = DURASI_STANDAR[self.prioritas]
        tambahan = (self.jumlah_unit - 1) * 0.5
        return durasi_dasar + tambahan

    def ubah_status(self, status_baru):
        """Memperbarui status tiket dan menambah catatan baru ke riwayat."""
        self.status = status_baru
        self.riwayat.append((status_baru, waktu_sekarang()))

    def ke_dict(self):
        """Mengubah objek tiket menjadi dictionary agar siap ditampilkan di tabel."""
        deskripsi_singkat = self.deskripsi
        if len(deskripsi_singkat) > 45:
            deskripsi_singkat = deskripsi_singkat[:45] + "..."
        return {
            "Kode": self.kode,
            "Tanggal": self.waktu_lapor,
            "Kategori": self.kategori,
            "Lokasi": self.lokasi,
            "Pelapor": self.nama_pelapor,
            "Deskripsi": deskripsi_singkat,
            "Prioritas": self.prioritas,
            "Estimasi (Jam)": self.estimasi_jam(),
            "Status": self.status,
        }


class TiketIT(Tiket):
    """Class turunan Tiket untuk laporan kerusakan fasilitas kategori IT."""

    def __init__(self, kode, nama_pelapor, kontak, lokasi, deskripsi, jumlah_unit, prioritas, status="Menunggu", waktu_lapor=None):
        """Memanggil konstruktor induk dan mengatur kategori menjadi IT."""
        super().__init__(kode, nama_pelapor, kontak, lokasi, deskripsi, jumlah_unit, prioritas, status, waktu_lapor)
        self.kategori = "IT"

    def estimasi_jam(self):
        """Menghitung estimasi tiket IT: setengah dari induk, minimal 1 jam."""
        hasil = super().estimasi_jam() * 0.5
        if hasil < 1:
            return 1.0
        return hasil


class TiketSarpras(Tiket):
    """Class turunan Tiket untuk laporan kerusakan sarana dan prasarana."""

    def __init__(self, kode, nama_pelapor, kontak, lokasi, deskripsi, jumlah_unit, prioritas, status="Menunggu", waktu_lapor=None):
        """Memanggil konstruktor induk dan mengatur kategori menjadi Sarpras."""
        super().__init__(kode, nama_pelapor, kontak, lokasi, deskripsi, jumlah_unit, prioritas, status, waktu_lapor)
        self.kategori = "Sarpras"

    def estimasi_jam(self):
        """Menghitung estimasi tiket Sarpras: hasil induk ditambah 2 jam tunggu material."""
        return super().estimasi_jam() + 2


def buat_tiket(kategori, nomor, nama, kontak, lokasi, deskripsi, jumlah_unit):
    """Membuat objek TiketIT atau TiketSarpras dengan kode unik dan prioritas otomatis."""
    # Format nomor tiket 4 digit, misalnya 1 menjadi NF-0001
    kode = "NF-" + str(nomor).zfill(4)
    nama_bersih = nama.strip()
    kontak_bersih = kontak.strip()
    lokasi_bersih = lokasi.strip()
    deskripsi_bersih = deskripsi.strip()
    prioritas = tentukan_prioritas(deskripsi_bersih, lokasi_bersih)
    if kategori == "IT":
        return TiketIT(kode, nama_bersih, kontak_bersih, lokasi_bersih, deskripsi_bersih, jumlah_unit, prioritas)
    return TiketSarpras(kode, nama_bersih, kontak_bersih, lokasi_bersih, deskripsi_bersih, jumlah_unit, prioritas)


def validasi_input(nama, kontak, lokasi, deskripsi):
    """Memvalidasi input formulir laporan dan mengembalikan list pesan error."""
    pesan_error = []
    if nama.strip() == "":
        pesan_error.append("Nama pelapor tidak boleh kosong.")
    kontak_bersih = kontak.strip()
    if kontak_bersih == "":
        pesan_error.append("Kontak (No. HP/WA) tidak boleh kosong.")
    elif not kontak_bersih.isdigit():
        pesan_error.append("Kontak hanya boleh berisi angka.")
    elif len(kontak_bersih) < 10 or len(kontak_bersih) > 13:
        pesan_error.append("Kontak harus terdiri dari 10 sampai 13 digit.")
    if lokasi.strip() == "":
        pesan_error.append("Lokasi ruangan tidak boleh kosong.")
    deskripsi_bersih = deskripsi.strip()
    if deskripsi_bersih == "":
        pesan_error.append("Deskripsi kerusakan tidak boleh kosong.")
    elif len(deskripsi_bersih) < 10:
        pesan_error.append("Deskripsi kerusakan minimal 10 karakter.")
    return pesan_error


def tentukan_prioritas(deskripsi, lokasi):
    """Menentukan prioritas Tinggi, Sedang, atau Rendah dari deskripsi dan lokasi."""
    deskripsi_kecil = deskripsi.lower()
    lokasi_kecil = lokasi.lower()
    # Cek kata mendesak satu per satu menggunakan perulangan
    for kata in KATA_URGENT:
        if kata in deskripsi_kecil:
            return "Tinggi"
    # Jika bukan urgent tetapi di ruang lab atau kelas, prioritas Sedang
    if "lab" in lokasi_kecil or "kelas" in lokasi_kecil:
        return "Sedang"
    return "Rendah"

def cari_tiket(daftar_tiket, kode):
    """Mencari objek tiket berdasarkan kode dengan perulangan (None jika tidak ada)."""
    kode_cari = kode.strip().upper()
    if kode_cari == "":
        return None
    for tiket in daftar_tiket:
        if tiket.kode.upper() == kode_cari:
            return tiket
    return None

def filter_tiket(daftar_tiket, kategori, status, lokasi):
    """Menyaring daftar tiket berdasarkan kategori, status, dan lokasi."""
    hasil = []
    for tiket in daftar_tiket:
        cocok_kategori = kategori == "Semua" or tiket.kategori == kategori
        cocok_status = status == "Semua" or tiket.status == status
        cocok_lokasi = lokasi == "Semua" or tiket.lokasi == lokasi
        if cocok_kategori and cocok_status and cocok_lokasi:
            hasil.append(tiket)
    return hasil

def daftar_lokasi_unik(daftar_tiket):
    """Mengambil lokasi unik menggunakan set lalu mengembalikannya sebagai list terurut."""
    lokasi_set = set()
    for tiket in daftar_tiket:
        lokasi_set.add(tiket.lokasi)
    return sorted(list(lokasi_set))
