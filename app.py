import datetime

import streamlit as st
import logika

st.set_page_config(page_title="Study Planner", page_icon="📚")

# ------------------------------------------------------------
# DATA SESI (hilang saat halaman di-refresh, tanpa database)
# ------------------------------------------------------------
if "data" not in st.session_state:
    st.session_state.data = logika.inisialisasi_data()
if "akun" not in st.session_state:
    st.session_state.akun = {}
if "sudah_masuk" not in st.session_state:
    st.session_state.sudah_masuk = False
if "nama_pengguna" not in st.session_state:
    st.session_state.nama_pengguna = ""

data = st.session_state.data


# ------------------------------------------------------------
# LAYAR 1: LOGIN ATAU REGISTRASI (OPSIONAL)
# ------------------------------------------------------------
def halaman_login():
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


# ------------------------------------------------------------
# LAYAR 2: BERANDA
# ------------------------------------------------------------
def halaman_beranda():
    nama = st.session_state.nama_pengguna
    st.title("Selamat datang" + (", " + nama if nama else ""))
    st.write("Pilih fitur di sidebar.")

    ringkasan = logika.ringkasan_beranda(data)
    kol1, kol2, kol3 = st.columns(3)
    kol1.metric("Kuliah", ringkasan["kuliah"])
    kol2.metric("Tugas", ringkasan["tugas"])
    kol3.metric("Jam", ringkasan["jam"])


# ------------------------------------------------------------
# LAYAR 3: JADWAL KULIAH
# ------------------------------------------------------------
def halaman_jadwal():
    st.title("Jadwal kuliah")

    with st.form("form_jadwal", clear_on_submit=True):
        nama_matkul = st.text_input("Nama mata kuliah")
        hari = st.selectbox("Hari", logika.DAFTAR_HARI)
        jam_mulai = st.time_input("Jam mulai", value=datetime.time(8, 0))
        jam_selesai = st.time_input("Jam selesai", value=datetime.time(9, 40))
        kirim = st.form_submit_button("Tambah")

    if kirim:
        jadwal_baru = {
            "nama_matkul": nama_matkul,
            "hari": hari,
            "jam_mulai": jam_mulai.strftime("%H:%M"),
            "jam_selesai": jam_selesai.strftime("%H:%M"),
        }
        valid, pesan = logika.validasi_jadwal(jadwal_baru)

        if not valid:
            st.error(pesan)
        else:
            bentrok = logika.cek_bentrok(jadwal_baru, data["jadwal"])
            if bentrok:
                nama = ", ".join(j["nama_matkul"] for j in bentrok)
                st.warning("Jadwal bentrok dengan: " + nama)
            else:
                data["jadwal"].append(jadwal_baru)
                st.success("Jadwal berhasil ditambahkan.")

    if data["jadwal"]:
        st.dataframe(logika.data_tabel_jadwal(data["jadwal"]), hide_index=True)


# ------------------------------------------------------------
# LAYAR 4: TUGAS DAN PENGINGAT
# ------------------------------------------------------------
def halaman_tugas():
    st.title("Tugas")

    with st.form("form_tugas", clear_on_submit=True):
        nama_tugas = st.text_input("Nama tugas")
        matkul_tugas = st.text_input("Mata kuliah")
        sisa_hari = st.number_input("Sisa hari menuju tenggat", step=1, value=3)
        jenis = st.radio("Jenis tugas", ["Individu", "Kelompok"], horizontal=True)
        jumlah_anggota = st.number_input(
            "Jumlah anggota (isi jika kelompok)", min_value=0, step=1, value=0
        )
        kirim_tugas = st.form_submit_button("Simpan")

    if kirim_tugas:
        valid, pesan = logika.validasi_tugas(nama_tugas, matkul_tugas, sisa_hari, jenis)

        if not valid:
            st.error(pesan)
        else:
            tugas_baru = logika.buat_tugas(
                nama_tugas, matkul_tugas, sisa_hari, jenis, jumlah_anggota
            )
            data["tugas"].append(tugas_baru)
            st.success("Tugas berhasil ditambahkan.")

    if data["tugas"]:
        st.dataframe(logika.data_tabel_tugas(data["tugas"]), hide_index=True)

        # Tandai tugas selesai (dipakai untuk evaluasi)
        belum_selesai = [t for t in data["tugas"] if not t.selesai]

        if belum_selesai:
            pilihan = st.selectbox(
                "Pilih tugas yang sudah selesai",
                range(len(belum_selesai)),
                format_func=lambda i: belum_selesai[i].nama
                + " ("
                + belum_selesai[i].matkul
                + ")",
            )
            if st.button("Tandai selesai"):
                belum_selesai[pilihan].tandai_selesai()
                st.rerun()
        else:
            st.success("Semua tugas sudah selesai.")


# ------------------------------------------------------------
# LAYAR 5: SESI BELAJAR
# ------------------------------------------------------------
def halaman_sesi():
    st.title("Catat sesi belajar")

    pilihan_matkul = logika.daftar_matkul(data["jadwal"])

    if not pilihan_matkul:
        st.info("Tambah mata kuliah di menu Jadwal dulu.")
    else:
        with st.form("form_sesi", clear_on_submit=True):
            matkul_sesi = st.selectbox("Mata kuliah", pilihan_matkul)
            durasi = st.number_input("Durasi (menit)", step=1, value=60)
            hari_sesi = st.selectbox("Hari", logika.DAFTAR_HARI)
            kirim_sesi = st.form_submit_button("Catat")

        if kirim_sesi:
            valid, pesan = logika.validasi_sesi(matkul_sesi, durasi, hari_sesi)

            if not valid:
                st.error(pesan)
            else:
                data["sesi"].append(logika.buat_sesi(matkul_sesi, durasi, hari_sesi))
                st.success("Sesi tersimpan.")

    if data["sesi"]:
        st.dataframe(logika.data_tabel_rekap(data["sesi"]), hide_index=True)


# ------------------------------------------------------------
# LAYAR 6: EVALUASI EFEKTIVITAS
# ------------------------------------------------------------
def halaman_evaluasi():
    st.title("Evaluasi belajar")

    target = st.number_input(
        "Target jam per minggu", min_value=0.0, step=0.5, value=10.0
    )

    if st.button("Evaluasi"):
        valid, pesan = logika.validasi_target(target)

        if not valid:
            st.error(pesan)
        else:
            hasil = logika.evaluasi_belajar(data["sesi"], data["tugas"], target)

            st.progress(min(hasil["persen"], 100.0) / 100)
            kol1, kol2, kol3 = st.columns(3)
            kol1.metric("Capaian", str(hasil["persen"]) + "%")
            kol2.metric("Hari belajar", hasil["hari_belajar"])
            kol3.metric("Tugas selesai", hasil["tugas_selesai"])
            st.write("Kategori: " + hasil["kategori"])
            st.info("Saran: " + hasil["saran"])


# ------------------------------------------------------------
# ALUR UTAMA
# ------------------------------------------------------------
if not st.session_state.sudah_masuk:
    halaman_login()
    st.stop()

st.sidebar.title("Menu")
menu = st.sidebar.radio(
    "Pilih halaman",
    ["Beranda", "Jadwal", "Tugas", "Sesi belajar", "Evaluasi"],
    label_visibility="collapsed",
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