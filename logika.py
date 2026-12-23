import hashlib
from datetime import datetime

# ============================================================
# 0. INISIALISASI DATA
# ============================================================

def inisialisasi_data():
    "Membuat wadah data kosong untuk aplikasi."
    return {
        "jadwal": [],
        "tugas": [],
        "sesi": [],
    }

# ============================================================
# FITUR 1: PENGELOLAAN JADWAL KULIAH
# ============================================================

URUTAN_HARI = {
    "Senin": 1, "Selasa": 2, "Rabu": 3, "Kamis": 4,
    "Jumat": 5, "Sabtu": 6, "Minggu": 7,
}

DAFTAR_HARI = list(URUTAN_HARI.keys())

# Pilihan jam: 00:00 sampai 23:55
DAFTAR_JAM = []
for jam in range(24):
    for menit in range(0, 60, 5):
        DAFTAR_JAM.append(str(jam).zfill(2) + ":" + str(menit).zfill(2))


# Nama matkul yang bentrok
def gabung_nama_matkul(daftar_jadwal):
    nama = []
    for jadwal in daftar_jadwal:
        nama.append(jadwal["nama_matkul"])
    return ", ".join(nama)


# Tugas yang belum selesai
def ambil_belum_selesai(daftar_tugas):
    hasil = []
    for tugas in daftar_tugas:
        if not tugas.selesai:
            hasil.append(tugas)
    return hasil


# Tulisan untuk pilihan tugas
def buat_label_tugas(daftar_tugas):
    label = []
    for tugas in daftar_tugas:
        nomor = len(label) + 1
        label.append(str(nomor) + ". " + tugas.nama + " (" + tugas.matkul + ")")
    return label

def ubah_waktu(jam):
    "Mengubah teks jam HH:MM menjadi objek datetime."
    return datetime.strptime(jam.strip(), "%H:%M")


def validasi_jadwal(jadwal):
    "Memeriksa kelengkapan data, hari, format jam, dan urutan waktu."

    if not isinstance(jadwal, dict):
        return False, "Data jadwal harus berbentuk dictionary."

    kolom_wajib = ("nama_matkul", "hari", "jam_mulai", "jam_selesai")

    for kolom in kolom_wajib:
        if kolom not in jadwal or not str(jadwal[kolom]).strip():
            return False, "Semua data jadwal wajib diisi."

    if jadwal["hari"] not in URUTAN_HARI:
        return False, "Nama hari tidak valid."

    try:
        mulai = ubah_waktu(jadwal["jam_mulai"])
        selesai = ubah_waktu(jadwal["jam_selesai"])
    except (ValueError, AttributeError, TypeError):
        return False, "Format jam tidak valid. Gunakan HH:MM (contoh: 08:30)."

    if selesai <= mulai:
        return False, "Jam selesai harus lebih besar dari jam mulai."

    return True, "Jadwal valid."


def cek_bentrok(jadwal_baru, daftar_jadwal):
    """
    Memeriksa apakah jadwal baru bertabrakan dengan
    jadwal yang sudah tersimpan.

    Bentrok terjadi jika hari sama dan rentang waktu
    kedua jadwal saling bertumpang tindih.
    """

    mulai_baru = ubah_waktu(jadwal_baru["jam_mulai"])
    selesai_baru = ubah_waktu(jadwal_baru["jam_selesai"])

    daftar_bentrok = []

    for jadwal in daftar_jadwal:
        # Hanya membandingkan jadwal pada hari yang sama
        if jadwal["hari"] == jadwal_baru["hari"]:
            mulai_lama = ubah_waktu(jadwal["jam_mulai"])
            selesai_lama = ubah_waktu(jadwal["jam_selesai"])

            # Memeriksa apakah waktu saling bertabrakan
            if mulai_baru < selesai_lama and selesai_baru > mulai_lama:
                daftar_bentrok.append(jadwal)

    return daftar_bentrok


def urutkan_jadwal(daftar_jadwal):
    "Mengurutkan jadwal berdasarkan hari dan jam mulai."

    return sorted(
        daftar_jadwal,
        key=lambda jadwal: (
            URUTAN_HARI[jadwal["hari"]],
            ubah_waktu(jadwal["jam_mulai"]),
        )
    )

# ============================================================
# FITUR 2: PENGELOLAAN TUGAS DAN PENGINGAT TENGGAT
# ============================================================
IKON_STATUS = {"Terlambat": "🔴", "Mendesak": "🟡", "Aman": "🟢"}

# ------------------------------------------------------------
# CLASS TUGAS
# ------------------------------------------------------------

class Tugas:
    BATAS_MENDESAK = 2

    def __init__(self, nama, matkul, sisa_hari):
        self.nama = nama
        self.matkul = matkul
        self.sisa_hari = int(sisa_hari)
        self.jenis = "Individu"
        self.selesai = False

    def status(self):
        "Menentukan status berdasarkan sisa hari."

        if self.sisa_hari < 0:
            return "Terlambat"
        elif self.sisa_hari <= self.BATAS_MENDESAK:
            return "Mendesak"
        else:
            return "Aman"

    def teks_tenggat(self):
        "Mengubah sisa hari menjadi teks."

        if self.sisa_hari < 0:
            return "lewat " + str(abs(self.sisa_hari)) + " hari"
        elif self.sisa_hari == 0:
            return "hari ini"

        return str(self.sisa_hari) + " hari"

    def pengingat(self):
        "Memberikan pesan pengingat sesuai status tugas."

        if self.selesai:
            return "Tugas sudah selesai."
        elif self.status() == "Terlambat":
            return "Tugas sudah lewat tenggat! Segera kumpulkan."
        elif self.status() == "Mendesak":
            return (
                "Tenggat tinggal "
                + str(self.sisa_hari)
                + " hari lagi. Kerjakan sekarang!"
            )

        return (
            "Masih ada "
            + str(self.sisa_hari)
            + " hari. Cicil dari sekarang."
        )

    def tandai_selesai(self):
        "Mengubah status tugas menjadi selesai."
        self.selesai = True

# ------------------------------------------------------------
# CLASS TUGAS KELOMPOK
# Inheritance dari class Tugas
# ------------------------------------------------------------

class TugasKelompok(Tugas):

    def __init__(self, nama, matkul, sisa_hari, jumlah_anggota=None):
        super().__init__(nama, matkul, sisa_hari)

        self.jenis = "Kelompok"
        self.jumlah_anggota = jumlah_anggota

    def pengingat(self):
        "Memberikan pengingat khusus tugas kelompok."

        if self.selesai:
            return "Tugas kelompok sudah selesai."

        if self.status() == "Terlambat":
            return (
                "Tugas kelompok sudah lewat tenggat! "
                "Segera koordinasi dan kumpulkan."
            )

        if self.jumlah_anggota:
            awal = (
                "Tugas kelompok ("
                + str(self.jumlah_anggota)
                + " anggota). "
            )
        else:
            awal = "Tugas kelompok. "

        return (
            awal
            + "Segera koordinasi! Sisa "
            + str(self.sisa_hari)
            + " hari."
        )

# ------------------------------------------------------------
# VALIDASI DAN PEMBUATAN TUGAS
# ------------------------------------------------------------

def validasi_tugas(nama, matkul, sisa_hari, jenis):
    "Memeriksa input tugas sebelum objek dibuat."

    if not str(nama).strip() or not str(matkul).strip():
        return False, "Input tidak boleh kosong!"

    try:
        int(sisa_hari)
    except (ValueError, TypeError):
        return False, "Sisa hari harus berupa angka bulat!"

    if jenis not in ("Individu", "Kelompok"):
        return False, "Jenis tugas harus Individu atau Kelompok!"

    return True, "Tugas valid."


def buat_tugas(nama, matkul, sisa_hari, jenis, jumlah_anggota=None):
    "Membuat objek sesuai jenis tugas."

    nama = str(nama).strip()
    matkul = str(matkul).strip()

    if jenis == "Kelompok":
        return TugasKelompok(
            nama,
            matkul,
            sisa_hari,
            jumlah_anggota,
        )

    return Tugas(nama, matkul, sisa_hari)

# ------------------------------------------------------------
# PENGURUTAN TUGAS - MERGE SORT (REKURSIF)
# ------------------------------------------------------------

def _gabung_terurut(kiri, kanan):
    "Menggabungkan dua bagian list yang sudah terurut."

    hasil = []
    i = 0
    j = 0

    while i < len(kiri) and j < len(kanan):

        if kiri[i].sisa_hari <= kanan[j].sisa_hari:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1

    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])

    return hasil


def urutkan_tugas(daftar_tugas):
    "Mengurutkan tugas berdasarkan tenggat terdekat."

    if len(daftar_tugas) <= 1:
        return list(daftar_tugas)

    tengah = len(daftar_tugas) // 2
    kiri = urutkan_tugas(daftar_tugas[:tengah])
    kanan = urutkan_tugas(daftar_tugas[tengah:])

    return _gabung_terurut(kiri, kanan)

# ------------------------------------------------------------
# DATA TABEL TUGAS UNTUK APP.PY
# ------------------------------------------------------------

def data_tabel_tugas(daftar_tugas):
    "Mengubah objek tugas menjadi list dictionary untuk tabel."

    baris = []

    for tugas in urutkan_tugas(daftar_tugas):
        baris.append({
            "Tugas": tugas.nama,
            "Mata Kuliah": tugas.matkul,
            "Jenis": tugas.jenis,
            "Tenggat": tugas.teks_tenggat(),
            "Status": IKON_STATUS[tugas.status()] + " " + tugas.status(),
            "Selesai": "Ya" if tugas.selesai else "Belum",
            "Pengingat": tugas.pengingat(),
        })

    return baris

# ============================================================
# FITUR 3: PENCATATAN SESI BELAJAR
# ============================================================

def validasi_sesi(matkul, durasi_menit, hari):
    "Memeriksa input sesi belajar."
    if matkul == "":
        return False, "Mata kuliah tidak boleh kosong!"
    try:
        durasi = int(durasi_menit)
    except ValueError:
        return False, "Durasi harus berupa angka bulat!"
    if durasi <= 0:
        return False, "Durasi harus lebih dari 0 menit!"
    if hari not in DAFTAR_HARI:
        return False, "Nama hari tidak valid."
    return True, "Sesi valid."


def buat_sesi(matkul, durasi_menit, hari):
    "Membuat satu sesi belajar."
    return (matkul, int(durasi_menit), hari)


def rekap_jam_belajar(daftar_sesi):
    "Menjumlahkan jam belajar per mata kuliah."
    total_jam = {}
    for matkul, menit, hari in daftar_sesi:
        if matkul not in total_jam:
            total_jam[matkul] = 0
        total_jam[matkul] += menit / 60
    return total_jam


def data_tabel_rekap(daftar_sesi):
    "Menyiapkan isi tabel rekap."
    rekap = rekap_jam_belajar(daftar_sesi)
    baris = []
    for matkul in rekap:
        jam = round(rekap[matkul], 2)
        baris.append({"Mata Kuliah": matkul, "Total Jam Belajar": jam})
    return baris

# ============================================================
# FITUR 4: EVALUASI EFEKTIVITAS BELAJAR
# ============================================================

BATAS_BAIK = 80
BATAS_CUKUP = 50


def validasi_target(target_jam):
    "Memeriksa target jam belajar per minggu."

    try:
        target = float(target_jam)
    except (ValueError, TypeError):
        return False, "Target harus berupa angka!"

    if target <= 0:
        return False, "Target harus lebih dari 0 jam!"

    return True, "Target valid."


def hitung_hari_belajar(daftar_sesi):
    "Menghitung jumlah hari belajar yang berbeda memakai set."

    hari_unik = set()

    for matkul, menit, hari in daftar_sesi:
        hari_unik.add(hari)

    return len(hari_unik)


def hitung_tugas_selesai(daftar_tugas):
    "Menghitung jumlah tugas yang sudah ditandai selesai."

    jumlah = 0

    for tugas in daftar_tugas:
        if tugas.selesai:
            jumlah += 1

    return jumlah


def tentukan_kategori(persen):
    "Menentukan kategori capaian berdasarkan persentase."

    if persen >= BATAS_BAIK:
        return "Baik"
    elif persen >= BATAS_CUKUP:
        return "Cukup"
    else:
        return "Kurang"


def buat_saran(kategori):
    "Memberikan saran singkat sesuai kategori capaian."

    if kategori == "Baik":
        return "Capaian belajar sudah baik. Pertahankan konsistensinya."
    elif kategori == "Cukup":
        return "Capaian cukup. Tambah durasi belajar agar target tercapai."
    return "Capaian masih kurang. Sisihkan waktu belajar setiap hari."


def evaluasi_belajar(daftar_sesi, daftar_tugas, target_jam):
    """
    Menghitung evaluasi efektivitas belajar.

    Hasil berupa dictionary berisi total jam, persentase capaian,
    jumlah hari belajar, jumlah tugas selesai, kategori, dan saran.
    """

    total_menit = 0

    for matkul, menit, hari in daftar_sesi:
        total_menit += menit

    total_jam = total_menit / 60
    persen = total_jam / float(target_jam) * 100
    kategori = tentukan_kategori(persen)

    return {
        "total_jam": round(total_jam, 2),
        "persen": round(persen, 1),
        "hari_belajar": hitung_hari_belajar(daftar_sesi),
        "tugas_selesai": hitung_tugas_selesai(daftar_tugas),
        "kategori": kategori,
        "saran": buat_saran(kategori),
    }

# ============================================================
# TAMBAHAN UNTUK ANTARMUKA: TABEL JADWAL, BERANDA, AKUN
# ============================================================

def data_tabel_jadwal(daftar_jadwal):
    "Mengubah jadwal menjadi list dictionary untuk tabel."

    baris = []

    for jadwal in urutkan_jadwal(daftar_jadwal):
        baris.append({
            "Hari": jadwal["hari"],
            "Mata Kuliah": jadwal["nama_matkul"],
            "Jam": jadwal["jam_mulai"] + " - " + jadwal["jam_selesai"],
        })

    return baris


def ringkasan_beranda(data):
    "Menghitung angka ringkasan untuk halaman beranda."

    total_jam = 0

    for jam in rekap_jam_belajar(data["sesi"]).values():
        total_jam += jam

    return {
        "kuliah": len(data["jadwal"]),
        "tugas": len(data["tugas"]),
        "jam": round(total_jam, 2),
    }


def daftar_matkul(daftar_jadwal):
    "Mengambil nama mata kuliah unik dari jadwal memakai set."

    nama_unik = set()

    for jadwal in daftar_jadwal:
        nama_unik.add(jadwal["nama_matkul"])

    return sorted(nama_unik)


def acak_sandi(sandi):
    "Mengubah sandi menjadi hash agar tidak tersimpan sebagai teks biasa."

    return hashlib.sha256(sandi.encode("utf-8")).hexdigest()


def daftar_akun(akun, username, sandi):
    "Membuat akun baru di dictionary akun (disimpan selama sesi)."

    username = str(username).strip()

    if not username or not str(sandi).strip():
        return False, "Username dan password tidak boleh kosong!"

    if len(str(sandi)) < 4:
        return False, "Password minimal 4 karakter!"

    if username in akun:
        return False, "Username sudah dipakai!"

    akun[username] = acak_sandi(str(sandi))
    return True, "Akun berhasil dibuat. Silakan masuk."


def masuk_akun(akun, username, sandi):
    "Memeriksa username dan password."

    username = str(username).strip()

    if username in akun and akun[username] == acak_sandi(str(sandi)):
        return True, "Berhasil masuk."

    return False, "Username atau password salah!"

# ============================================================
# PENGUJIAN baru bisa dijalankan di terminal,
# belum bisa diaplikasi
# ============================================================

if __name__ == "__main__":
    data = inisialisasi_data()

    # ========================================================
    # PENGUJIAN FITUR 1: PENGELOLAAN JADWAL KULIAH
    # ========================================================
    print("\n" + "=" * 68)
    print("PENGUJIAN FITUR 1 - CEK BENTROK JADWAL KULIAH")
    print("=" * 68)

    contoh_jadwal = [
        {"nama_matkul": "Bahasa Indonesia", "hari": "Senin",
         "jam_mulai": "13:00", "jam_selesai": "14:40"},
        {"nama_matkul": "Organisasi dan Arsitektur Komputer", "hari": "Senin",
         "jam_mulai": "15:00", "jam_selesai": "16:40"},
        {"nama_matkul": "Literasi Digital", "hari": "Selasa",
         "jam_mulai": "08:00", "jam_selesai": "09:40"},
        {"nama_matkul": "Pembentukan Karakter", "hari": "Selasa",
         "jam_mulai": "10:00", "jam_selesai": "11:40"},
        {"nama_matkul": "Matematika Komputer", "hari": "Rabu",
         "jam_mulai": "08:00", "jam_selesai": "10:30"},
        {"nama_matkul": "Dasar-dasar Pemrograman", "hari": "Rabu",
         "jam_mulai": "13:00", "jam_selesai": "15:30"},
        {"nama_matkul": "Sistem Operasi", "hari": "Kamis",
         "jam_mulai": "08:30", "jam_selesai": "11:00"},
        {"nama_matkul": "Desain UI/UX", "hari": "Kamis",
         "jam_mulai": "13:00", "jam_selesai": "15:30"},
    ]

    jumlah_aman = 0
    jumlah_bentrok = 0
    jumlah_tidak_valid = 0

    for jadwal in contoh_jadwal:
        valid, pesan = validasi_jadwal(jadwal)
        if not valid:
            jumlah_tidak_valid += 1
            print(f"[TIDAK VALID] {jadwal['nama_matkul']}: {pesan}")
            continue

        bentrok = cek_bentrok(jadwal, data["jadwal"])
        if bentrok:
            jumlah_bentrok += 1
            nama_bentrok = ", ".join(item["nama_matkul"] for item in bentrok)
            print(f"[BENTROK] {jadwal['nama_matkul']} bertabrakan dengan {nama_bentrok}")
        else:
            data["jadwal"].append(jadwal)
            jumlah_aman += 1
            print(
                f"[AMAN] {jadwal['hari']:<8} {jadwal['jam_mulai']}-"
                f"{jadwal['jam_selesai']} | {jadwal['nama_matkul']}"
            )

    print("\nDaftar jadwal yang berhasil disimpan:")
    print("-" * 68)
    for jadwal in urutkan_jadwal(data["jadwal"]):
        print(
            f"{jadwal['hari']:<8} | {jadwal['jam_mulai']}-"
            f"{jadwal['jam_selesai']} | {jadwal['nama_matkul']}"
        )
    print("-" * 68)
    print(
        f"Ringkasan: {jumlah_aman} aman, {jumlah_bentrok} bentrok, "
        f"{jumlah_tidak_valid} tidak valid."
    )

    # ========================================================
    # PENGUJIAN FITUR 2: PENGELOLAAN TUGAS DAN TENGGAT
    # ========================================================
    print("\n" + "=" * 68)
    print("PENGUJIAN FITUR 2 - PENGELOLAAN TUGAS DAN TENGGAT")
    print("=" * 68)

    # Contoh tugas menggunakan mata kuliah dari jadwal kelompok.
    contoh_tugas = [
        ("Rangkuman Materi", "Bahasa Indonesia", 5, "Individu", None),
        ("Presentasi Materi", "Organisasi dan Arsitektur Komputer", 1, "Individu", None),
        ("Tugas Literasi Digital", "Literasi Digital", 4, "Individu", None),
        ("Tugas Pembentukan Karakter", "Pembentukan Karakter", 7, "Individu", None),
        ("Latihan Soal", "Matematika Komputer", 2, "Individu", None),
        ("Proyek Study Planner", "Dasar-dasar Pemrograman", 3, "Kelompok", 4),
        ("Laporan Praktikum", "Sistem Operasi", 6, "Kelompok", 4),
        ("Proyek Desain Website", "Desain UI/UX", 8, "Kelompok", 4),
    ]

    for nama, matkul, sisa, jenis, anggota in contoh_tugas:
        valid, pesan = validasi_tugas(nama, matkul, sisa, jenis)
        if valid:
            data["tugas"].append(buat_tugas(nama, matkul, sisa, jenis, anggota))
        else:
            print(f"[TIDAK VALID] {nama}: {pesan}")

    print(f"Jumlah tugas berhasil dibuat: {len(data['tugas'])}")
    print("\nDaftar tugas (diurutkan berdasarkan tenggat terdekat):")
    print("-" * 100)
    for nomor, baris in enumerate(data_tabel_tugas(data["tugas"]), start=1):
        print(
            f"{nomor:>2}. {baris['Tugas']} | {baris['Mata Kuliah']} | "
            f"{baris['Jenis']} | Tenggat: {baris['Tenggat']} | "
            f"Status: {baris['Status']}"
        )
        print(f"    {baris['Pengingat']}")
    print("-" * 100)

    print("\nPengujian validasi tugas:")
    kasus_validasi = [
        ("", "Dasar-dasar Pemrograman", 3, "Individu"),
        ("Laporan", "Sistem Operasi", "abc", "Individu"),
        ("Laporan", "Desain UI/UX", 3, "Pasangan"),
    ]
    for kasus in kasus_validasi:
        print(f"- {validasi_tugas(*kasus)[1]}")

    # ========================================================
    # PENGUJIAN FITUR 3: PENCATATAN SESI BELAJAR
    # ========================================================
    print("\n" + "=" * 68)
    print("PENGUJIAN FITUR 3 - REKAP JAM BELAJAR")
    print("=" * 68)

    contoh_sesi = [
        buat_sesi("Matematika Komputer", 90, "Senin"),
        buat_sesi("Matematika Komputer", 30, "Selasa"),
        buat_sesi("Sistem Operasi", 45, "Senin"),
    ]

    for baris in data_tabel_rekap(contoh_sesi):
        print(f"{baris['Mata Kuliah']}: {baris['Total Jam Belajar']} jam")

    print("\nPengujian validasi sesi:")
    kasus_sesi = [
        ("", 60, "Senin"),
        ("Sistem Operasi", "abc", "Senin"),
        ("Sistem Operasi", -10, "Senin"),
        ("Sistem Operasi", 60, "Hari Ini"),
    ]
    for kasus in kasus_sesi:
        print(f"- {validasi_sesi(*kasus)[1]}")

    # ========================================================
    # PENGUJIAN FITUR 4: EVALUASI EFEKTIVITAS BELAJAR
    # ========================================================
    print("\n" + "=" * 68)
    print("PENGUJIAN FITUR 4 - EVALUASI EFEKTIVITAS BELAJAR")
    print("=" * 68)

    data["tugas"][0].tandai_selesai()
    hasil = evaluasi_belajar(contoh_sesi, data["tugas"], 4)

    for kunci, nilai in hasil.items():
        print(f"{kunci}: {nilai}")

    print("\nPengujian validasi target:")
    for target in (0, -5, "abc"):
        print(f"- {validasi_target(target)[1]}")

    # ========================================================
    # PENGUJIAN TAMBAHAN: AKUN DAN BERANDA
    # ========================================================
    print("\n" + "=" * 68)
    print("PENGUJIAN TAMBAHAN - AKUN DAN BERANDA")
    print("=" * 68)

    akun = {}
    print(daftar_akun(akun, "nicky", "abcd")[1])
    print(daftar_akun(akun, "nicky", "abcd")[1])
    print(daftar_akun(akun, "", "abcd")[1])
    print(masuk_akun(akun, "nicky", "abcd")[1])
    print(masuk_akun(akun, "nicky", "salah")[1])
    print(ringkasan_beranda({"jadwal": [], "tugas": [], "sesi": contoh_sesi}))
