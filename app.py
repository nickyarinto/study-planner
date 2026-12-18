import streamlit as st
import logika

st.set_page_config(page_title="Study Planner", page_icon="📚")

# Wadah data dari logika.py, disimpan selama sesi
if "data" not in st.session_state:
    st.session_state.data = logika.inisialisasi_data()
data = st.session_state.data

st.title("Study Planner")
st.write("Aplikasi jadwal, tugas, dan evaluasi belajar mahasiswa.")

# Empat tab sesuai empat fitur di proposal
tab1, tab2, tab3, tab4 = st.tabs([
    "Jadwal Kuliah",
    "Tugas dan Pengingat",
    "Sesi Belajar",
    "Evaluasi",
])

with tab1:
    st.header("Pengelolaan Jadwal Kuliah")

    with st.form("form_jadwal", clear_on_submit=True):
        nama_matkul = st.text_input("Nama mata kuliah")
        hari = st.selectbox("Hari", logika.DAFTAR_HARI)
        jam_mulai = st.text_input("Jam mulai (HH:MM)", placeholder="08:00")
        jam_selesai = st.text_input("Jam selesai (HH:MM)", placeholder="09:40")
        kirim = st.form_submit_button("Tambah jadwal")

    if kirim:
        jadwal_baru = {
            "nama_matkul": nama_matkul,
            "hari": hari,
            "jam_mulai": jam_mulai,
            "jam_selesai": jam_selesai,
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
        st.table(logika.urutkan_jadwal(data["jadwal"]))

with tab2:
    st.header("Pengelolaan Tugas dan Pengingat Tenggat")

    with st.form("form_tugas", clear_on_submit=True):
        nama_tugas = st.text_input("Nama tugas")
        matkul_tugas = st.text_input("Mata kuliah")
        sisa_hari = st.number_input("Sisa hari menuju tenggat", step=1, value=3)
        jenis = st.selectbox("Jenis tugas", ["Individu", "Kelompok"])
        jumlah_anggota = st.number_input(
            "Jumlah anggota (isi jika kelompok)", min_value=0, step=1, value=0
        )
        kirim_tugas = st.form_submit_button("Tambah tugas")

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
        st.table(logika.data_tabel_tugas(data["tugas"]))

with tab3:
    st.header("Pencatatan Sesi Belajar")

    with st.form("form_sesi", clear_on_submit=True):
        matkul_sesi = st.text_input("Mata kuliah")
        durasi = st.number_input("Durasi belajar (menit)", step=1, value=60)
        hari_sesi = st.selectbox("Hari belajar", logika.DAFTAR_HARI)
        kirim_sesi = st.form_submit_button("Catat sesi")

    if kirim_sesi:
        valid, pesan = logika.validasi_sesi(matkul_sesi, durasi, hari_sesi)

        if not valid:
            st.error(pesan)
        else:
            sesi_baru = logika.buat_sesi(matkul_sesi, durasi, hari_sesi)
            data["sesi"].append(sesi_baru)
            st.success("Sesi belajar berhasil dicatat.")

    if data["sesi"]:
        tabel = logika.data_tabel_rekap(data["sesi"])
        total_semua = sum(baris["Total Jam Belajar"] for baris in tabel)
        st.metric("Total jam belajar", round(total_semua, 2))
        st.table(tabel)

with tab4:
    st.header("Evaluasi Efektivitas Belajar")
    st.write("Fitur ini sedang dikerjakan.")