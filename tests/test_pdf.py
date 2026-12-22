import json
from pathlib import Path

from vak.laporan_pdf import buat_pdf
from vak.scoring import hitung

DATA = Path(__file__).parent.parent / "data"
SOAL = json.loads((DATA / "soal.json").read_text(encoding="utf-8"))
TEKS = json.loads((DATA / "hasil.json").read_text(encoding="utf-8"))


def _jawaban(situasi: str, v=3, a=3, k=3) -> dict:
    nilai = {"v": v, "a": a, "k": k}
    j = {s["id"]: m for s, m in zip(SOAL["situasi"], situasi, strict=True)}
    j |= {p["id"]: nilai[p["modalitas"]] for p in SOAL["pernyataan"]}
    return j


def _hasil(situasi="v" * 18, v=5, a=1, k=1):
    return hitung(SOAL, _jawaban(situasi, v, a, k), 300)


def _halaman(pdf_bytes: bytes) -> int:
    return pdf_bytes.count(b"/Type /Page") - pdf_bytes.count(b"/Type /Pages")


def test_pdf_awalan():
    assert buat_pdf("", "umum", _hasil(), TEKS).startswith(b"%PDF")


def test_pdf_nama_khusus_tanpa_error():
    h = _hasil()
    for nama in ["", "N" * 40, "Nama 😀 emoji"]:
        data = buat_pdf(nama, "umum", h, TEKS)
        assert data.startswith(b"%PDF")


def test_pdf_maksimal_dua_halaman():
    ganda = _hasil("v" * 9 + "a" * 9, 4, 4, 2)
    seimbang = _hasil("v" * 6 + "a" * 6 + "k" * 6, 4, 4, 4)
    for h in (ganda, seimbang, _hasil()):
        data = buat_pdf("Nama Panjang " * 10, "kerja", h, TEKS)
        assert _halaman(data) <= 2
