import json
from pathlib import Path

import pytest

from vak.scoring import bulatkan, hitung

SOAL = json.loads(
    (Path(__file__).parent.parent / "data" / "soal.json").read_text(encoding="utf-8")
)


def buat(situasi: str, v=3, a=3, k=3) -> dict:
    nilai = {"v": v, "a": a, "k": k}
    jawaban = {s["id"]: m for s, m in zip(SOAL["situasi"], situasi, strict=True)}
    jawaban |= {p["id"]: nilai[p["modalitas"]] for p in SOAL["pernyataan"]}
    return jawaban


@pytest.mark.parametrize(
    "situasi,nilai,kategori,utama,persen",
    [
        ("v" * 18, (5, 1, 1), "tunggal", ("v",), {"v": 88, "a": 6, "k": 6}),
        ("k" * 18, (1, 1, 5), "tunggal", ("k",), {"v": 6, "a": 6, "k": 88}),
        ("v" * 9 + "a" * 9, (4, 4, 2), "ganda", ("v", "a"), {"v": 46, "a": 46, "k": 8}),
        ("v" * 8 + "a" * 6 + "k" * 4, (4, 3, 3), "cenderung", ("v",), {"v": 43, "a": 32, "k": 25}),
        ("v" * 6 + "a" * 6 + "k" * 6, (4, 4, 4), "seimbang", ("v", "a", "k"), {"v": 34, "a": 33, "k": 33}),
    ],
)
def test_kategori(situasi, nilai, kategori, utama, persen):
    h = hitung(SOAL, buat(situasi, *nilai))
    assert (h.kategori, h.utama) == (kategori, utama)
    assert sum(h.skor.values()) == pytest.approx(100)
    hasil = bulatkan(h.skor)
    assert sum(hasil.values()) == 100
    assert all(abs(hasil[m] - persen[m]) <= 1 for m in persen)


def test_catatan():
    assert hitung(SOAL, buat("v" * 18, 5, 1, 1), 89).catatan == ("terlalu_cepat",)
    assert hitung(SOAL, buat("v" * 18, 5, 1, 1), 90).catatan == ()
    assert hitung(SOAL, buat("v" * 18), 300).catatan == ("jawaban_seragam",)
    assert hitung(SOAL, buat("v" * 18, 1, 5, 1), 300).catatan == ("kurang_selaras",)


def test_menolak_jawaban_tidak_sah():
    kurang = buat("v" * 18)
    kurang.pop("P01")
    with pytest.raises(ValueError):
        hitung(SOAL, kurang)
    with pytest.raises(ValueError):
        hitung(SOAL, buat("v" * 18) | {"S01": "x"})
    with pytest.raises(ValueError):
        hitung(SOAL, buat("v" * 18) | {"P01": 6})
