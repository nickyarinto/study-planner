import hashlib

# ============================================================
# DATA AWAL
# ============================================================

URUTAN_HARI = {
    "Senin": 1, "Selasa": 2, "Rabu": 3, "Kamis": 4,
    "Jumat": 5, "Sabtu": 6, "Minggu": 7,
}
DAFTAR_HARI = list(URUTAN_HARI.keys())

IKON_STATUS = {"Terlambat": "🔴", "Mendesak": "🟡", "Aman": "🟢"}

BATAS_BAIK = 80
BATAS_CUKUP = 50


def inisialisasi_data():
    """Membuat wadah data kosong."""
    return {"jadwal": [], "tugas": [], "sesi": []}


def buat_daftar_jam():
    """Membuat pilihan jam 00:00 sampai 23:55, tiap 5 menit."""
    daftar = []
    for jam in range(24):
        for menit in range(0, 60, 5):
            daftar.append(str(jam).zfill(2) + ":" + str(menit).zfill(2))
    return daftar


DAFTAR_JAM = buat_daftar_jam()


# ============================================================
# FITUR 1: JADWAL KULIAH
# ============================================================

def ubah_menit(teks_jam):
    """Mengubah "HH:MM" jadi jumlah menit. Hasil -1 kalau salah."""
    bagian = str(teks_jam).strip().split(":")
    if len(bagian) != 2:
        return -1
    if not bagian[0].isdigit() or not bagian[1].isdigit():
        return -1

    jam = int(bagian[0])
    menit = int(bagian[1])
    if jam > 23 or menit > 59:
        return -1
    return jam * 60 + menit


def validasi_jadwal(jadwal):
    """Memeriksa isian jadwal."""
    for kolom in ("nama_matkul", "hari", "jam_mulai", "jam_selesai"):
        if kolom not in jadwal or str(jadwal[kolom]).strip() == "":
            return False, "Semua data jadwal wajib diisi."

    if jadwal["hari"] not in URUTAN_HARI:
        return False, "Nama hari tidak valid."

    mulai = ubah_menit(jadwal["jam_mulai"])
    selesai = ubah_menit(jadwal["jam_selesai"])
    if mulai == -1 or selesai == -1:
        return False, "Format jam tidak valid. Gunakan HH:MM (contoh: 08:30)."
    if selesai <= mulai:
        return False, "Jam selesai harus lebih besar dari jam mulai."

    return True, "Jadwal valid."


def cek_bentrok(jadwal_baru, daftar_jadwal):
    """Mencari jadwal lama yang jamnya menabrak jadwal baru."""
    mulai_baru = ubah_menit(jadwal_baru["jam_mulai"])
    selesai_baru = ubah_menit(jadwal_baru["jam_selesai"])
    daftar_bentrok = []

    for jadwal in daftar_jadwal:
        if jadwal["hari"] == jadwal_baru["hari"]:
            mulai_lama = ubah_menit(jadwal["jam_mulai"])
            selesai_lama = ubah_menit(jadwal["jam_selesai"])
            if mulai_baru < selesai_lama and selesai_baru > mulai_lama:
                daftar_bentrok.append(jadwal)

    return daftar_bentrok


def gabung_nama_matkul(daftar_jadwal):
    """Menggabungkan nama mata kuliah dengan koma."""
    daftar_nama = []
    for jadwal in daftar_jadwal:
        daftar_nama.append(jadwal["nama_matkul"])
    return ", ".join(daftar_nama)


def kunci_jadwal(jadwal):
    """Patokan urutan: hari dulu, baru jam mulai."""
    return (URUTAN_HARI[jadwal["hari"]], ubah_menit(jadwal["jam_mulai"]))


def urutkan_jadwal(daftar_jadwal):
    """Mengurutkan jadwal."""
    return sorted(daftar_jadwal, key=kunci_jadwal)


def data_tabel_jadwal(daftar_jadwal):
    """Menyiapkan isi tabel jadwal."""
    baris = []
    for jadwal in urutkan_jadwal(daftar_jadwal):
        baris.append({
            "Hari": jadwal["hari"],
            "Mata Kuliah": jadwal["nama_matkul"],
            "Jam": jadwal["jam_mulai"] + " - " + jadwal["jam_selesai"],
        })
    return baris


def daftar_matkul(daftar_jadwal):
    """Mengambil nama mata kuliah tanpa dobel (pakai set)."""
    nama_unik = set()
    for jadwal in daftar_jadwal:
        nama_unik.add(jadwal["nama_matkul"])
    return sorted(nama_unik)


# ============================================================
# FITUR 2: TUGAS
# ============================================================

class Tugas:
    """Satu tugas individu."""

    def __init__(self, nama, matkul, sisa_hari):
        self.nama = nama
        self.matkul = matkul
        self.sisa_hari = int(sisa_hari)
        self.jenis = "Individu"
        self.selesai = False

    def status(self):
        """Status berdasarkan sisa hari."""
        if self.sisa_hari < 0:
            return "Terlambat"
        elif self.sisa_hari <= 2:
            return "Mendesak"
        else:
            return "Aman"

    def teks_tenggat(self):
        """Sisa hari dalam bentuk tulisan."""
        if self.sisa_hari < 0:
            return "lewat " + str(-self.sisa_hari) + " hari"
        elif self.sisa_hari == 0:
            return "hari ini"
        else:
            return str(self.sisa_hari) + " hari"

    def pengingat(self):
        """Pesan pengingat."""
        if self.selesai:
            return "Tugas sudah selesai."
        elif self.status() == "Terlambat":
            return "Tugas sudah lewat tenggat! Segera kumpulkan."
        elif self.status() == "Mendesak":
            return "Tenggat tinggal " + str(self.sisa_hari) + " hari lagi. Kerjakan sekarang!"
        else:
            return "Masih ada " + str(self.sisa_hari) + " hari. Cicil dari sekarang."

    def tandai_selesai(self):
        """Menandai tugas selesai."""
        self.selesai = True


class TugasKelompok(Tugas):
    """Tugas kelompok, turunan dari Tugas (inheritance)."""

    def __init__(self, nama, matkul, sisa_hari, jumlah_anggota=None):
        super().__init__(nama, matkul, sisa_hari)
        self.jenis = "Kelompok"
        self.jumlah_anggota = jumlah_anggota

    def pengingat(self):
        """Pesan pengingat khusus kelompok."""
        if self.selesai:
            return "Tugas kelompok sudah selesai."
        if self.status() == "Terlambat":
            return "Tugas kelompok sudah lewat tenggat! Segera koordinasi dan kumpulkan."

        awal = "Tugas kelompok. "
        if self.jumlah_anggota:
            awal = "Tugas kelompok (" + str(self.jumlah_anggota) + " anggota). "
        return awal + "Segera koordinasi! Sisa " + str(self.sisa_hari) + " hari."


def validasi_tugas(nama, matkul, sisa_hari, jenis):
    """Memeriksa isian tugas."""
    if str(nama).strip() == "" or str(matkul).strip() == "":
        return False, "Input tidak boleh kosong!"

    try:
        int(sisa_hari)
    except (ValueError, TypeError):
        return False, "Sisa hari harus berupa angka bulat!"

    if jenis not in ("Individu", "Kelompok"):
        return False, "Jenis tugas harus Individu atau Kelompok!"

    return True, "Tugas valid."


def buat_tugas(nama, matkul, sisa_hari, jenis, jumlah_anggota=None):
    """Membuat objek tugas sesuai jenisnya."""
    nama = str(nama).strip()
    matkul = str(matkul).strip()

    if jenis == "Kelompok":
        return TugasKelompok(nama, matkul, sisa_hari, jumlah_anggota)
    return Tugas(nama, matkul, sisa_hari)


def gabung_terurut(kiri, kanan):
    """Menggabungkan dua list yang sudah urut."""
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
    return hasil + kiri[i:] + kanan[j:]


def urutkan_tugas(daftar_tugas):
    """Merge sort (rekursif): tenggat terdekat di atas."""
    if len(daftar_tugas) <= 1:
        return daftar_tugas

    tengah = len(daftar_tugas) // 2
    kiri = urutkan_tugas(daftar_tugas[:tengah])
    kanan = urutkan_tugas(daftar_tugas[tengah:])
    return gabung_terurut(kiri, kanan)


def data_tabel_tugas(daftar_tugas):
    """Menyiapkan isi tabel tugas."""
    baris = []
    for tugas in urutkan_tugas(daftar_tugas):
        selesai = "Belum"
        if tugas.selesai:
            selesai = "Ya"

        baris.append({
            "Tugas": tugas.nama,
            "Mata Kuliah": tugas.matkul,
            "Jenis": tugas.jenis,
            "Tenggat": tugas.teks_tenggat(),
            "Status": IKON_STATUS[tugas.status()] + " " + tugas.status(),
            "Selesai": selesai,
            "Pengingat": tugas.pengingat(),
        })
    return baris


def ambil_belum_selesai(daftar_tugas):
    """Mengambil tugas yang belum selesai."""
    hasil = []
    for tugas in daftar_tugas:
        if not tugas.selesai:
            hasil.append(tugas)
    return hasil


def buat_label_tugas(daftar_tugas):
    """Membuat tulisan pilihan: nomor. Nama (Matkul)."""
    daftar_label = []
    nomor = 1
    for tugas in daftar_tugas:
        daftar_label.append(str(nomor) + ". " + tugas.nama + " (" + tugas.matkul + ")")
        nomor += 1
    return daftar_label


# ============================================================
# FITUR 3: SESI BELAJAR
# ============================================================

def validasi_sesi(matkul, durasi_menit, hari):
    """Memeriksa isian sesi belajar."""
    if str(matkul).strip() == "":
        return False, "Mata kuliah tidak boleh kosong!"

    try:
        durasi = int(durasi_menit)
    except (ValueError, TypeError):
        return False, "Durasi harus berupa angka bulat!"

    if durasi <= 0:
        return False, "Durasi harus lebih dari 0 menit!"
    if hari not in URUTAN_HARI:
        return False, "Nama hari tidak valid."

    return True, "Sesi valid."


def buat_sesi(matkul, durasi_menit, hari):
    """Satu sesi disimpan sebagai tuple."""
    return (str(matkul).strip(), int(durasi_menit), hari)


def rekap_jam_belajar(daftar_sesi):
    """Menjumlahkan jam belajar per mata kuliah."""
    total_jam = {}
    for matkul, menit, hari in daftar_sesi:
        if matkul not in total_jam:
            total_jam[matkul] = 0
        total_jam[matkul] += menit / 60
    return total_jam


def data_tabel_rekap(daftar_sesi):
    """Menyiapkan isi tabel rekap."""
    rekap = rekap_jam_belajar(daftar_sesi)
    baris = []
    for matkul in rekap:
        baris.append({
            "Mata Kuliah": matkul,
            "Total Jam Belajar": round(rekap[matkul], 2),
        })
    return baris


# ============================================================
# FITUR 4: EVALUASI
# ============================================================

def validasi_target(target_jam):
    """Memeriksa target jam per minggu."""
    try:
        target = float(target_jam)
    except (ValueError, TypeError):
        return False, "Target harus berupa angka!"

    if target <= 0:
        return False, "Target harus lebih dari 0 jam!"
    return True, "Target valid."


def hitung_total_jam(daftar_sesi):
    """Total jam dari semua sesi."""
    total_menit = 0
    for matkul, menit, hari in daftar_sesi:
        total_menit += menit
    return total_menit / 60


def hitung_hari_belajar(daftar_sesi):
    """Jumlah hari yang berbeda (pakai set)."""
    hari_unik = set()
    for matkul, menit, hari in daftar_sesi:
        hari_unik.add(hari)
    return len(hari_unik)


def hitung_tugas_selesai(daftar_tugas):
    """Jumlah tugas yang sudah selesai."""
    return len(daftar_tugas) - len(ambil_belum_selesai(daftar_tugas))


def tentukan_kategori(persen):
    """Kategori capaian."""
    if persen >= BATAS_BAIK:
        return "Baik"
    elif persen >= BATAS_CUKUP:
        return "Cukup"
    else:
        return "Kurang"


def buat_saran(kategori):
    """Saran sesuai kategori."""
    if kategori == "Baik":
        return "Capaian belajar sudah baik. Pertahankan konsistensinya."
    elif kategori == "Cukup":
        return "Capaian cukup. Tambah durasi belajar agar target tercapai."
    else:
        return "Capaian masih kurang. Sisihkan waktu belajar setiap hari."


def evaluasi_belajar(daftar_sesi, daftar_tugas, target_jam):
    """Menghitung hasil evaluasi belajar."""
    total_jam = hitung_total_jam(daftar_sesi)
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
# BERANDA DAN AKUN
# ============================================================

def ringkasan_beranda(data):
    """Angka ringkasan untuk beranda."""
    return {
        "kuliah": len(data["jadwal"]),
        "tugas": len(data["tugas"]),
        "jam": round(hitung_total_jam(data["sesi"]), 2),
    }


def acak_sandi(sandi):
    """Menyamarkan sandi (hash) supaya tidak tersimpan apa adanya."""
    return hashlib.sha256(sandi.encode("utf-8")).hexdigest()


def daftar_akun(akun, username, sandi):
    """Membuat akun baru (hanya selama sesi)."""
    username = str(username).strip()
    sandi = str(sandi)

    if username == "" or sandi.strip() == "":
        return False, "Username dan password tidak boleh kosong!"
    if len(sandi) < 4:
        return False, "Password minimal 4 karakter!"
    if username in akun:
        return False, "Username sudah dipakai!"

    akun[username] = acak_sandi(sandi)
    return True, "Akun berhasil dibuat. Silakan masuk."


def masuk_akun(akun, username, sandi):
    """Memeriksa username dan password."""
    username = str(username).strip()
    if username in akun and akun[username] == acak_sandi(str(sandi)):
        return True, "Berhasil masuk."
    return False, "Username atau password salah!"


# ============================================================
# PENGUJIAN (jalankan: python logika.py)
# ============================================================

def cetak_judul(judul):
    """Judul dengan garis pembatas."""
    print("\n" + "=" * 68)
    print(judul)
    print("=" * 68)


def uji_jadwal(data):
    """Menguji cek bentrok jadwal."""
    cetak_judul("PENGUJIAN FITUR 1 - CEK BENTROK JADWAL KULIAH")
    contoh = [
        ("Bahasa Indonesia", "Senin", "13:00", "14:40"),
        ("Organisasi dan Arsitektur Komputer", "Senin", "15:00", "16:40"),
        ("Literasi Digital", "Selasa", "08:00", "09:40"),
        ("Pembentukan Karakter", "Selasa", "10:00", "11:40"),
        ("Matematika Komputer", "Rabu", "08:00", "10:30"),
        ("Dasar-dasar Pemrograman", "Rabu", "13:00", "15:30"),
        ("Sistem Operasi", "Kamis", "08:30", "11:00"),
        ("Desain UI/UX", "Kamis", "13:00", "15:30"),
    ]

    for nama, hari, mulai, selesai in contoh:
        jadwal = {"nama_matkul": nama, "hari": hari,
                  "jam_mulai": mulai, "jam_selesai": selesai}
        valid, pesan = validasi_jadwal(jadwal)
        if not valid:
            print("[TIDAK VALID] " + nama + ": " + pesan)
        elif cek_bentrok(jadwal, data["jadwal"]):
            print("[BENTROK] " + nama)
        else:
            data["jadwal"].append(jadwal)
            print("[AMAN] " + hari + " " + mulai + "-" + selesai + " | " + nama)


def uji_tugas(data):
    """Menguji pembuatan dan validasi tugas."""
    cetak_judul("PENGUJIAN FITUR 2 - PENGELOLAAN TUGAS DAN TENGGAT")
    contoh = [
        ("Rangkuman Materi", "Bahasa Indonesia", 5, "Individu", None),
        ("Presentasi Materi", "Organisasi dan Arsitektur Komputer", 1, "Individu", None),
        ("Tugas Literasi Digital", "Literasi Digital", 4, "Individu", None),
        ("Tugas Pembentukan Karakter", "Pembentukan Karakter", 7, "Individu", None),
        ("Latihan Soal", "Matematika Komputer", 2, "Individu", None),
        ("Proyek Study Planner", "Dasar-dasar Pemrograman", 3, "Kelompok", 4),
        ("Laporan Praktikum", "Sistem Operasi", 6, "Kelompok", 4),
        ("Proyek Desain Website", "Desain UI/UX", 8, "Kelompok", 4),
    ]

    for nama, matkul, sisa, jenis, anggota in contoh:
        data["tugas"].append(buat_tugas(nama, matkul, sisa, jenis, anggota))

    for baris in data_tabel_tugas(data["tugas"]):
        print(baris["Tugas"] + " | " + baris["Tenggat"] + " | " + baris["Status"])
        print("    " + baris["Pengingat"])

    print("\nPengujian validasi tugas:")
    kasus = [
        ("", "Dasar-dasar Pemrograman", 3, "Individu"),
        ("Laporan", "Sistem Operasi", "abc", "Individu"),
        ("Laporan", "Desain UI/UX", 3, "Pasangan"),
    ]
    for nama, matkul, sisa, jenis in kasus:
        valid, pesan = validasi_tugas(nama, matkul, sisa, jenis)
        print("- " + pesan)


def uji_evaluasi(data, contoh_sesi):
    """Menguji evaluasi belajar."""
    cetak_judul("PENGUJIAN FITUR 4 - EVALUASI EFEKTIVITAS BELAJAR")
    data["tugas"][0].tandai_selesai()
    hasil = evaluasi_belajar(contoh_sesi, data["tugas"], 4)
    for kunci in hasil:
        print(kunci + ": " + str(hasil[kunci]))

    print("\nPengujian validasi target:")
    for target in (0, -5, "abc"):
        valid, pesan = validasi_target(target)
        print("- " + pesan)


def uji_akun(contoh_sesi):
    """Menguji akun dan ringkasan beranda."""
    cetak_judul("PENGUJIAN TAMBAHAN - AKUN DAN BERANDA")
    akun = {}
    print(daftar_akun(akun, "nicky", "abcd")[1])
    print(daftar_akun(akun, "nicky", "abcd")[1])
    print(daftar_akun(akun, "", "abcd")[1])
    print(masuk_akun(akun, "nicky", "abcd")[1])
    print(masuk_akun(akun, "nicky", "salah")[1])
    print(ringkasan_beranda({"jadwal": [], "tugas": [], "sesi": contoh_sesi}))


if __name__ == "__main__":
    data_uji = inisialisasi_data()
    uji_jadwal(data_uji)
    uji_tugas(data_uji)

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

    uji_evaluasi(data_uji, contoh_sesi)
    uji_akun(contoh_sesi)