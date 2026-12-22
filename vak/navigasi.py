"""State dan perpindahan soal. Semua perubahan lewat callback on_click."""
import json
import random
import secrets
import time
from pathlib import Path

import streamlit as st

DATA = Path(__file__).resolve().parent.parent / "data"


@st.cache_data
def muat(nama: str) -> dict:
    return json.loads((DATA / nama).read_text(encoding="utf-8"))


def susun_soal(soal: dict, seed: int) -> list[dict]:
    """Acak urutan situasi dan pilihannya, serta urutan pernyataan."""
    rng = random.Random(seed)
    situasi = rng.sample(soal["situasi"], len(soal["situasi"]))
    pernyataan = rng.sample(soal["pernyataan"], len(soal["pernyataan"]))
    daftar = [
        {
            "id": s["id"],
            "jenis": "situasi",
            "teks": s["teks"],
            "pilihan": [(m, s[m]) for m in rng.sample("vak", 3)],
        }
        for s in situasi
    ]
    daftar += [
        {"id": p["id"], "jenis": "pernyataan", "teks": p["teks"]} for p in pernyataan
    ]
    return daftar


def siapkan() -> None:
    s = st.session_state
    if "halaman" not in s:
        s.halaman = "beranda"
        s.nama = ""
        s.konteks = "umum"
        s.jawaban = {}
        s.indeks = 0
        s.jeda_dilihat = False
        s.mulai = None
        s.durasi = None
        s.urutan = susun_soal(muat("soal.json"), secrets.randbits(32))


def ke(halaman: str) -> None:
    st.session_state.halaman = halaman


def mulai_tes() -> None:
    st.session_state.mulai = time.monotonic()
    st.session_state.indeks = 0
    ke("soal")


def ke_soal(indeks: int) -> None:
    st.session_state.indeks = indeks
    ke("soal")


def jawab(indeks: int, nilai) -> None:
    """Indeks dikirim eksplisit agar klik ganda tidak melompati soal."""
    s = st.session_state
    s.jawaban[s.urutan[indeks]["id"]] = nilai
    if indeks + 1 < len(s.urutan):
        s.indeks = indeks + 1
    else:
        ke("tinjau")


def selesai() -> None:
    s = st.session_state
    if s.durasi is None and s.mulai is not None:
        s.durasi = time.monotonic() - s.mulai
    ke("hasil")


def ulangi() -> None:
    st.session_state.clear()
