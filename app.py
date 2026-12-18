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
    st.write("Fitur ini sedang dikerjakan.")

with tab3:
    st.header("Pencatatan Sesi Belajar")
    st.write("Fitur ini sedang dikerjakan.")

with tab4:
    st.header("Evaluasi Efektivitas Belajar")
    st.write("Fitur ini sedang dikerjakan.")