"""Perhitungan skor V-A-K. Fungsi murni tanpa ketergantungan pada Streamlit."""
from dataclasses import dataclass

MODALITAS = ("v", "a", "k")
BOBOT_SITUASI = 0.6
BOBOT_PERNYATAAN = 0.4
AMBANG = 12.0
DURASI_MINIMUM = 90  # detik; rata-rata 3 detik per soal


@dataclass(frozen=True)
class Hasil:
    skor: dict
    situasi: dict
    pernyataan: dict
    kategori: str
    utama: tuple
    catatan: tuple


def _puncak(nilai: dict) -> set:
    tertinggi = max(nilai.values())
    return {m for m in MODALITAS if abs(nilai[m] - tertinggi) < 1e-9}


def _kategori(skor: dict) -> tuple[str, tuple]:
    urut = sorted(MODALITAS, key=lambda m: -skor[m])
    s1, s2, s3 = (skor[m] for m in urut)
    # Pembulatan mencegah galat floating point tepat di ambang.
    if round(s1 - s2, 6) >= AMBANG:
        return "tunggal", (urut[0],)
    if round(s2 - s3, 6) >= AMBANG:
        return "ganda", (urut[0], urut[1])
    if round(s1 - s3, 6) >= AMBANG:
        return "cenderung", (urut[0],)
    return "seimbang", MODALITAS


def hitung(soal: dict, jawaban: dict, durasi: float | None = None) -> Hasil:
    situasi_id = [s["id"] for s in soal["situasi"]]
    modal_p = {p["id"]: p["modalitas"] for p in soal["pernyataan"]}
    if set(jawaban) != set(situasi_id) | set(modal_p):
        raise ValueError("Jawaban belum lengkap atau memuat id yang tidak dikenal")
    if any(jawaban[i] not in MODALITAS for i in situasi_id):
        raise ValueError("Jawaban situasi harus v, a, atau k")
    if any(jawaban[i] not in (1, 2, 3, 4, 5) for i in modal_p):
        raise ValueError("Jawaban pernyataan harus 1 sampai 5")

    pilih = [jawaban[i] for i in situasi_id]
    p1 = {m: pilih.count(m) / len(pilih) * 100 for m in MODALITAS}

    jumlah = {m: sum(jawaban[i] for i, x in modal_p.items() if x == m) for m in MODALITAS}
    total = sum(jumlah.values())
    p2 = {m: jumlah[m] / total * 100 for m in MODALITAS}

    skor = {m: BOBOT_SITUASI * p1[m] + BOBOT_PERNYATAAN * p2[m] for m in MODALITAS}
    kategori, utama = _kategori(skor)

    catatan = []
    if durasi is not None and durasi < DURASI_MINIMUM:
        catatan.append("terlalu_cepat")
    if len({jawaban[i] for i in modal_p}) == 1:
        catatan.append("jawaban_seragam")
    elif kategori != "seimbang" and not (_puncak(p1) & _puncak(p2)):
        catatan.append("kurang_selaras")
    return Hasil(skor, p1, p2, kategori, utama, tuple(catatan))


def bulatkan(skor: dict) -> dict:
    """Bulatkan ke persen utuh dengan jumlah tetap 100."""
    dasar = {m: int(skor[m]) for m in MODALITAS}
    sisa = 100 - sum(dasar.values())
    for m in sorted(MODALITAS, key=lambda x: -(skor[x] - dasar[x]))[:sisa]:
        dasar[m] += 1
    return dasar
