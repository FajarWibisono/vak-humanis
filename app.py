"""Router halaman dan CSS. Tanpa logika skor."""
import streamlit as st

from vak import navigasi, tampilan

st.set_page_config(
    page_title="Profil Komunikasi V-A-K",
    layout="centered",
    initial_sidebar_state="collapsed",
)

navigasi.siapkan()
tampilan.pasang_css()

halaman = st.session_state.halaman
if halaman == "beranda":
    tampilan.beranda()
elif halaman == "petunjuk":
    tampilan.petunjuk()
elif halaman == "soal":
    tampilan.soal()
elif halaman == "tinjau":
    tampilan.tinjau()
elif halaman == "hasil":
    tampilan.hasil()
else:
    tampilan.beranda()
