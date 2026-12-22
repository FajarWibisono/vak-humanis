from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _by_key(seq, key):
    for e in seq:
        if e.key == key:
            return e
    raise KeyError(key)


def _klik(at, key):
    _by_key(at.button, key).click()
    at.run()


def _mulai_cepat(at):
    _klik(at, "baca_petunjuk")
    _by_key(at.checkbox, "paham").check()
    at.run()
    _klik(at, "mulai")


def _jawab_semua(at):
    for _ in range(45):
        halaman = at.session_state["halaman"]
        if halaman == "hasil":
            return
        if halaman == "tinjau":
            _klik(at, "lihat_hasil")
            return
        indeks = at.session_state["indeks"]
        if indeks >= 18 and not at.session_state["jeda_dilihat"]:
            _klik(at, "lanjut_bagian2")
            continue
        sid = at.session_state["urutan"][indeks]["id"]
        tombol = [b for b in at.button if b.key and b.key.startswith(sid + "_")]
        tombol[0].click()
        at.run()


def test_alur_lengkap():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert at.session_state["halaman"] == "beranda"

    _by_key(at.text_input, "w_nama").input("Budi")
    at.run()
    _klik(at, "baca_petunjuk")
    assert at.session_state["halaman"] == "petunjuk"

    # Mulai tes terkunci sebelum kotak dicentang.
    assert _by_key(at.button, "mulai").disabled
    _by_key(at.checkbox, "paham").check()
    at.run()
    assert not _by_key(at.button, "mulai").disabled

    _klik(at, "mulai")
    assert at.session_state["halaman"] == "soal"

    _jawab_semua(at)
    assert at.session_state["halaman"] == "hasil"
    assert not at.exception


def test_kembali_mempertahankan_jawaban():
    at = AppTest.from_file(APP, default_timeout=30).run()
    _mulai_cepat(at)

    sid = at.session_state["urutan"][0]["id"]
    tombol = [b for b in at.button if b.key and b.key.startswith(sid + "_")]
    tombol[1].click()
    at.run()
    assert at.session_state["indeks"] == 1
    tersimpan = at.session_state["jawaban"][sid]

    _klik(at, "kembali")
    assert at.session_state["indeks"] == 0
    assert at.session_state["jawaban"][sid] == tersimpan
    assert not at.exception


def test_ulangi():
    at = AppTest.from_file(APP, default_timeout=30).run()
    _mulai_cepat(at)
    _jawab_semua(at)
    assert at.session_state["halaman"] == "hasil"

    _klik(at, "ulangi")
    _klik(at, "ya_ulang")
    assert at.session_state["halaman"] == "beranda"
    assert at.session_state["jawaban"] == {}
    assert not at.exception
