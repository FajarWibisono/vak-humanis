"""Laporan PDF hasil tes. Mengembalikan bytes, tanpa menulis ke disk."""
from datetime import datetime
from zoneinfo import ZoneInfo

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from vak import WARNA_MODALITAS
from vak.scoring import MODALITAS, bulatkan

BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]

TEKS_CATATAN = {
    "terlalu_cepat": "Tes selesai sangat cepat. Bila tadi terburu-buru, coba ulangi dengan santai agar hasilnya lebih menggambarkan Anda.",
    "jawaban_seragam": "Semua pernyataan di Bagian 2 mendapat nilai yang sama, sehingga hasil ini terutama ditentukan oleh Bagian 1.",
    "kurang_selaras": "Kedua bagian tes menunjukkan kecenderungan yang berbeda. Baca hasil ini sebagai gambaran awal; gaya Anda mungkin berubah menurut situasi.",
}

TEKS_TENTANG_HASIL = (
    "Hasil ini menggambarkan preferensi yang Anda laporkan saat ini dan dapat berubah menurut situasi. "
    "Model V-A-K populer dalam pelatihan NLP, tetapi riset independen umumnya tidak mendukung gagasan bahwa "
    "setiap orang memiliki satu modalitas utama yang tetap. Kuesioner ini belum divalidasi secara empiris. "
    "Gunakan sebagai bahan refleksi dan diskusi, bukan untuk seleksi, penilaian kinerja, atau diagnosis."
)


def _bersih(teks: str) -> str:
    return teks.encode("latin-1", "replace").decode("latin-1")


def _rgb(hexwarna: str) -> tuple:
    h = hexwarna.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _multi(pdf, w, h, txt):
    # fpdf2 >= 2.7 default new_x=RIGHT, yang menyisakan x di tepi kanan
    # untuk baris satu-baris; kita kembalikan ke kiri agar bisa beruntun.
    pdf.multi_cell(w, h, txt, align="L", new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def judul_kategori(kategori: str, utama: tuple, teks_hasil: dict) -> str:
    nama = {m: teks_hasil[m]["nama"] for m in MODALITAS}
    if kategori == "tunggal":
        return f"Kecenderungan utama Anda: {nama[utama[0]]}"
    if kategori == "ganda":
        return f"Perpaduan {nama[utama[0]]} dan {nama[utama[1]]}"
    if kategori == "cenderung":
        return f"Sedikit condong ke {nama[utama[0]]}"
    return "Profil seimbang"


def penjelasan_kategori(kategori: str, utama: tuple, teks_hasil: dict) -> str:
    nama = {m: teks_hasil[m]["nama"] for m in MODALITAS}
    if kategori == "tunggal":
        x = nama[utama[0]]
        return f"Jawaban Anda cukup konsisten mengarah ke {x}. Anda tetap memakai dua modalitas lainnya, hanya lebih jarang."
    if kategori == "ganda":
        x, y = nama[utama[0]], nama[utama[1]]
        return f"Anda nyaman memakai {x} dan {y}, dan dapat berganti sesuai situasi."
    if kategori == "cenderung":
        x = nama[utama[0]]
        return f"Ada kecondongan ringan ke {x}, tetapi jaraknya tipis. Anda cukup luwes memakai ketiganya."
    return "Ketiga modalitas Anda hampir setara. Anda cenderung menyesuaikan cara berkomunikasi dengan situasi dan lawan bicara."


def kartu_utama(kategori: str, utama: tuple) -> list:
    """Modalitas yang ditampilkan sebagai kartu; (m, ringkas)."""
    if kategori == "seimbang":
        return [(m, True) for m in MODALITAS]
    return [(m, False) for m in utama]


def _tanggal(tanggal) -> str:
    if tanggal is None:
        tanggal = datetime.now(ZoneInfo("Asia/Jakarta"))
    return f"{tanggal.day} {BULAN[tanggal.month - 1]} {tanggal.year}"


class _Laporan(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(*_rgb("#55625F"))
        self.cell(0, 6, _bersih("Humanis - Profil Komunikasi V-A-K"), align="R")
        self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*_rgb("#55625F"))
        self.cell(0, 10, _bersih(f"Halaman {self.page_no()}"), align="C")


def _batang(pdf, label: str, pct: int, warna):
    x = pdf.l_margin
    w_label = 34
    w_persen = 15
    w_bar = pdf.w - x - pdf.r_margin - w_label - w_persen
    y = pdf.get_y()
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*_rgb("#22302F"))
    pdf.cell(w_label, 5, _bersih(label))
    pdf.set_fill_color(*_rgb("#EDE8DC"))
    pdf.rect(x + w_label, y + 0.5, w_bar, 4, style="F")
    pdf.set_fill_color(*warna)
    pdf.rect(x + w_label, y + 0.5, w_bar * pct / 100, 4, style="F")
    pdf.set_xy(x + w_label + w_bar, y)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*_rgb("#22302F"))
    pdf.cell(w_persen, 5, f"{pct}%", align="R")
    pdf.ln(6)


def _section(pdf, judul: str, baris):
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.set_text_color(*_rgb("#0F5C63"))
    pdf.cell(0, 5, _bersih(judul))
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(*_rgb("#22302F"))
    for b in baris:
        _multi(pdf, 0, 4.8, _bersih("- " + b))


def _kartu(pdf, detail: dict, konteks: str, ringkas: bool, m: str):
    warna = _rgb(WARNA_MODALITAS[m])
    pdf.set_fill_color(*warna)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 10.5)
    pdf.cell(0, 7, _bersih("  " + detail["nama"]), fill=True)
    pdf.ln(7)
    pdf.set_text_color(*_rgb("#22302F"))
    pdf.set_font("Helvetica", "", 10)
    _multi(pdf, 0, 5, _bersih(detail["ringkas"]))
    pdf.ln(1)
    tips = detail["tips"].get(konteks, detail["tips"]["umum"])
    if ringkas:
        _section(pdf, "Tips", tips)
        return
    _section(pdf, "Kekuatan", detail["kekuatan"])
    _section(pdf, "Perlu diperhatikan", detail["perhatian"])
    _section(pdf, "Kata yang khas", [", ".join(detail["kata_khas"])])
    _section(pdf, "Tips", tips)


def buat_pdf(nama, konteks, hasil, teks_hasil, tanggal=None) -> bytes:
    pdf = _Laporan(orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_margins(15, 15, 15)
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(*_rgb("#0F5C63"))
    pdf.cell(0, 8, _bersih("Humanis"))
    pdf.ln(7)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*_rgb("#55625F"))
    pdf.cell(0, 5, _bersih("Profil Komunikasi V-A-K"))
    pdf.ln(5)
    if nama:
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(*_rgb("#22302F"))
        pdf.cell(0, 6, _bersih(f"Nama: {nama}"))
        pdf.ln(6)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*_rgb("#55625F"))
    pdf.cell(0, 6, _bersih(f"Tanggal: {_tanggal(tanggal)}"))
    pdf.ln(10)

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*_rgb("#22302F"))
    _multi(pdf, 0, 6, _bersih(judul_kategori(hasil.kategori, hasil.utama, teks_hasil)))
    pdf.ln(2)
    pdf.set_font("Helvetica", "", 11)
    _multi(pdf, 0, 5.5, _bersih(penjelasan_kategori(hasil.kategori, hasil.utama, teks_hasil)))
    pdf.ln(6)

    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*_rgb("#22302F"))
    pdf.cell(0, 6, _bersih("Skor Anda"))
    pdf.ln(7)
    bulat = bulatkan(hasil.skor)
    for m in MODALITAS:
        _batang(pdf, teks_hasil[m]["nama"], bulat[m], _rgb(WARNA_MODALITAS[m]))
        pdf.ln(2)
    pdf.ln(3)

    for m, ringkas in kartu_utama(hasil.kategori, hasil.utama):
        _kartu(pdf, teks_hasil[m], konteks, ringkas, m)
        pdf.ln(4)

    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*_rgb("#22302F"))
    pdf.cell(0, 6, _bersih("Cara menyesuaikan diri dengan lawan bicara"))
    pdf.ln(7)
    for m in MODALITAS:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(*_rgb(WARNA_MODALITAS[m]))
        pdf.cell(0, 5.5, _bersih(teks_hasil[m]["nama"]))
        pdf.ln(5.5)
        pdf.set_text_color(*_rgb("#22302F"))
        pdf.set_font("Helvetica", "", 10)
        for baris in teks_hasil[m]["cara_menghadapi"]:
            _multi(pdf, 0, 5, _bersih("- " + baris))
        pdf.ln(2)

    if hasil.catatan:
        pdf.ln(2)
        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(*_rgb("#22302F"))
        pdf.cell(0, 6, _bersih("Catatan"))
        pdf.ln(7)
        pdf.set_font("Helvetica", "", 10)
        for kode in hasil.catatan:
            _multi(pdf, 0, 5, _bersih("- " + TEKS_CATATAN[kode]))
        pdf.ln(3)

    pdf.set_font("Helvetica", "B", 11)
    pdf.set_text_color(*_rgb("#22302F"))
    pdf.cell(0, 6, _bersih("Tentang hasil ini"))
    pdf.ln(7)
    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(*_rgb("#55625F"))
    _multi(pdf, 0, 5, _bersih(TEKS_TENTANG_HASIL))

    return bytes(pdf.output())
