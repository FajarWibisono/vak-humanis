import json
from collections import Counter
from pathlib import Path

from vak.navigasi import susun_soal

DATA = Path(__file__).parent.parent / "data"
SOAL = json.loads((DATA / "soal.json").read_text(encoding="utf-8"))
HASIL = json.loads((DATA / "hasil.json").read_text(encoding="utf-8"))


def test_jumlah_dan_keseimbangan():
    assert len(SOAL["situasi"]) == 18
    assert Counter(p["modalitas"] for p in SOAL["pernyataan"]) == {"v": 4, "a": 4, "k": 4}
    semua = [x["id"] for x in SOAL["situasi"] + SOAL["pernyataan"]]
    assert len(set(semua)) == 30


def test_konten_hasil_lengkap():
    for m in "vak":
        assert set(HASIL[m]["tips"]) == {"kerja", "belajar", "umum"}
        assert HASIL[m]["kekuatan"] and HASIL[m]["cara_menghadapi"]


def test_pengacakan():
    a = susun_soal(SOAL, 1)
    assert a == susun_soal(SOAL, 1)
    assert a != susun_soal(SOAL, 2)
    assert [x["jenis"] for x in a] == ["situasi"] * 18 + ["pernyataan"] * 12
    assert len({s["pilihan"][0][0] for s in a[:18]}) > 1
    # Kunci modalitas pernyataan tidak ikut ke lapisan tampilan.
    assert all("modalitas" not in x for x in a)
