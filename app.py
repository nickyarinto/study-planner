import streamlit as st

import logika

st.set_page_config(page_title="Study Planner", page_icon="📚")

# Data sesi: hilang saat halaman di-refresh, tanpa database
if "data" not in st.session_state:
    st.session_state.data = logika.inisialisasi_data()
if "akun" not in st.session_state:
    st.session_state.akun = {}
if "sudah_masuk" not in st.session_state:
    st.session_state.sudah_masuk = False
if "nama_pengguna" not in st.session_state:
    st.session_state.nama_pengguna = ""

data = st.session_state.data


def halaman_login():
    """Layar masuk, daftar, atau lewati."""
    st.title("Study Planner")
    username = st.text_input("Username")
    sandi = st.text_input("Password", type="password")
    kol1, kol2, kol3 = st.columns(3)

    if kol1.button("Masuk"):
        valid, pesan = logika.masuk_akun(st.session_state.akun, username, sandi)
        if valid:
            st.session_state.sudah_masuk = True
            st.session_state.nama_pengguna = username.strip()
            st.rerun()
        else:
            st.error(pesan)

    if kol2.button("Daftar"):
        valid, pesan = logika.daftar_akun(st.session_state.akun, username, sandi)
        if valid:
            st.success(pesan)
        else:
            st.error(pesan)

    if kol3.button("Lewati tanpa akun"):
        st.session_state.sudah_masuk = True
        st.rerun()

    st.caption("Akun hanya tersimpan selama sesi dan hilang saat halaman dimuat ulang.")


def halaman_beranda():
    """Sapaan dan ringkasan."""
    nama = st.session_state.nama_pengguna
    if nama == "":
        st.title("Selamat datang")
    else:
        st.title("Selamat datang, " + nama)
    st.write("Pilih fitur di sidebar.")

    ringkasan = logika.ringkasan_beranda(data)
    kol1, kol2, kol3 = st.columns(3)
    kol1.metric("Kuliah", ringkasan["kuliah"])
    kol2.metric("Tugas", ringkasan["tugas"])
    kol3.metric("Jam", ringkasan["jam"])


def simpan_jadwal(jadwal_baru):
    """Cek jadwal, lalu simpan kalau aman."""
    valid, pesan = logika.validasi_jadwal(jadwal_baru)
    if not valid:
        st.error(pesan)
        return

    bentrok = logika.cek_bentrok(jadwal_baru, data["jadwal"])
    if bentrok:
        st.warning("Jadwal bentrok dengan: " + logika.gabung_nama_matkul(bentrok))
    else:
        data["jadwal"].append(jadwal_baru)
        st.success("Jadwal berhasil ditambahkan.")


def halaman_jadwal():
    """Form dan tabel jadwal kuliah."""
    st.title("Jadwal kuliah")

    with st.form("form_jadwal", clear_on_submit=True):
        nama_matkul = st.text_input("Nama mata kuliah")
        hari = st.selectbox("Hari", logika.DAFTAR_HARI)
        # index 96 = 08:00, index 116 = 09:40
        jam_mulai = st.selectbox("Jam mulai", logika.DAFTAR_JAM, index=96)
        jam_selesai = st.selectbox("Jam selesai", logika.DAFTAR_JAM, index=116)
        kirim = st.form_submit_button("Tambah")

    if kirim:
        jadwal_baru = {
            "nama_matkul": nama_matkul,
            "hari": hari,
            "jam_mulai": jam_mulai,
            "jam_selesai": jam_selesai,
        }
        simpan_jadwal(jadwal_baru)

    if data["jadwal"]:
        st.dataframe(logika.data_tabel_jadwal(data["jadwal"]), hide_index=True)


def form_tugas():
    """Form untuk menambah tugas."""
    with st.form("form_tugas", clear_on_submit=True):
        nama_tugas = st.text_input("Nama tugas")
        matkul_tugas = st.text_input("Mata kuliah")
        sisa_hari = st.number_input("Sisa hari menuju tenggat", step=1, value=3)
        jenis = st.selectbox("Jenis tugas", ["Individu", "Kelompok"])
        jumlah_anggota = st.number_input(
            "Jumlah anggota (isi jika kelompok)", min_value=0, step=1, value=0
        )
        kirim = st.form_submit_button("Simpan")

    if kirim:
        valid, pesan = logika.validasi_tugas(nama_tugas, matkul_tugas, sisa_hari, jenis)
        if valid:
            tugas_baru = logika.buat_tugas(
                nama_tugas, matkul_tugas, sisa_hari, jenis, jumlah_anggota
            )
            data["tugas"].append(tugas_baru)
            st.success("Tugas berhasil ditambahkan.")
        else:
            st.error(pesan)


def tandai_tugas():
    """Pilihan untuk menandai tugas selesai."""
    belum_selesai = logika.ambil_belum_selesai(data["tugas"])
    if not belum_selesai:
        st.success("Semua tugas sudah selesai.")
        return

    daftar_label = logika.buat_label_tugas(belum_selesai)
    label = st.selectbox("Pilih tugas yang sudah selesai", daftar_label)
    if st.button("Tandai selesai"):
        nomor = daftar_label.index(label)
        belum_selesai[nomor].tandai_selesai()
        st.rerun()


def halaman_tugas():
    """Halaman tugas."""
    st.title("Tugas")
    form_tugas()
    if data["tugas"]:
        st.dataframe(logika.data_tabel_tugas(data["tugas"]), hide_index=True)
        tandai_tugas()


def halaman_sesi():
    """Form dan rekap sesi belajar."""
    st.title("Catat sesi belajar")
    pilihan_matkul = logika.daftar_matkul(data["jadwal"])

    if not pilihan_matkul:
        st.info("Tambah mata kuliah di menu Jadwal dulu.")
    else:
        with st.form("form_sesi", clear_on_submit=True):
            matkul_sesi = st.selectbox("Mata kuliah", pilihan_matkul)
            durasi = st.number_input("Durasi (menit)", step=1, value=60)
            hari_sesi = st.selectbox("Hari", logika.DAFTAR_HARI)
            kirim = st.form_submit_button("Catat")

        if kirim:
            valid, pesan = logika.validasi_sesi(matkul_sesi, durasi, hari_sesi)
            if valid:
                data["sesi"].append(logika.buat_sesi(matkul_sesi, durasi, hari_sesi))
                st.success("Sesi tersimpan.")
            else:
                st.error(pesan)

    if data["sesi"]:
        st.dataframe(logika.data_tabel_rekap(data["sesi"]), hide_index=True)


def halaman_evaluasi():
    """Evaluasi capaian belajar."""
    st.title("Evaluasi belajar")
    target = st.number_input(
        "Target jam per minggu", min_value=0.0, step=0.5, value=10.0
    )

    if st.button("Evaluasi"):
        valid, pesan = logika.validasi_target(target)
        if not valid:
            st.error(pesan)
            return

        hasil = logika.evaluasi_belajar(data["sesi"], data["tugas"], target)
        kol1, kol2, kol3 = st.columns(3)
        kol1.metric("Capaian", str(hasil["persen"]) + "%")
        kol2.metric("Hari belajar", hasil["hari_belajar"])
        kol3.metric("Tugas selesai", hasil["tugas_selesai"])
        st.write("Kategori: " + hasil["kategori"])
        st.info("Saran: " + hasil["saran"])


# Alur utama
if not st.session_state.sudah_masuk:
    halaman_login()
    st.stop()

st.sidebar.title("Menu")
menu = st.sidebar.selectbox(
    "Pilih halaman", ["Beranda", "Jadwal", "Tugas", "Sesi belajar", "Evaluasi"]
)

if menu == "Beranda":
    halaman_beranda()
elif menu == "Jadwal":
    halaman_jadwal()
elif menu == "Tugas":
    halaman_tugas()
elif menu == "Sesi belajar":
    halaman_sesi()
else:
    halaman_evaluasi()