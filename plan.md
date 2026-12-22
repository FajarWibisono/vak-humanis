# PLAN: Profil Komunikasi V-A-K (Humanis)

Dokumen ini adalah instruksi kerja untuk OpenCode. Kerjakan fase demi fase sesuai urutan di Bagian 10. Isi berkas yang ditulis lengkap di sini (JSON, `scoring.py`, `navigasi.py`, tes) **disalin apa adanya**, tidak ditulis ulang atau diringkas.

## 1. Ringkasan produk

| Hal | Keputusan |
|---|---|
| Nama aplikasi | Profil Komunikasi V-A-K |
| Tujuan | Membantu seseorang mengenali kecenderungan modalitas komunikasinya: Visual, Auditori, Kinestetik |
| Pengguna | Peserta pelatihan korporat, pelajar/mahasiswa, masyarakat umum |
| Bahasa | Indonesia, sapaan "Anda" |
| Jumlah soal | 30: 18 situasi (pilih satu) + 12 pernyataan (skala 1-5) |
| Durasi | Sekitar 6-8 menit, tanpa batas waktu |
| Penyimpanan data | **Tidak ada.** Jawaban hanya hidup di `st.session_state` |
| Keluaran | Halaman hasil + PDF yang bisa diunduh |
| Teknologi | Python 3.12, Streamlit, fpdf2 |
| Repo | GitHub `FajarWibisono/vak-humanis`, branch `main` |
| Hosting | Streamlit Community Cloud, berkas utama `app.py` |

**Di luar cakupan versi 1:** login, database, analytics, halaman admin, AI/LLM, multi-bahasa. Jangan menambahkannya.

## 2. Dasar metodologi

Sumber awal adalah "Tes VAK" (PPTX, 15 soal A/B/C). Perbaikannya:

| Masalah di soal asli | Perbaikan |
|---|---|
| A selalu Visual, B Auditori, C Kinestetik | Urutan pilihan diacak per peserta |
| Beberapa pilihan tidak mewakili modalitasnya (misalnya harga buku, atau sound system di pilihan Visual) | Semua pilihan ditulis ulang |
| Hampir tidak ada soal tentang komunikasi | Soal diarahkan ke situasi komunikasi, ditambah 15 soal baru |
| Hanya satu format soal | Dua format, sehingga hasilnya bisa saling dicek |
| Tidak ada aturan skor | Skor, ambang kategori, dan catatan kualitas jawaban didefinisikan |

**Batas klaim (wajib dipatuhi di seluruh teks aplikasi):**

- Riset independen umumnya tidak mendukung klaim NLP bahwa setiap orang memiliki satu "sistem representasi utama" yang tetap.
- Instrumen ini belum melalui uji validitas dan reliabilitas empiris.
- Gunakan istilah "preferensi", "kecenderungan", "profil". Jangan gunakan "terbukti ilmiah", "akurat", "valid", "diagnosis", "tipe otak", atau "Anda adalah orang visual".
- Hasil tidak untuk seleksi, promosi, penilaian kinerja, atau diagnosis.

Rujukan untuk README:

- Sharpley, C. F. (1984, 1987), *Journal of Counseling Psychology*: tinjauan atas *preferred representational system*.
- Witkowski, T. (2012), *A Review of Research Findings on Neuro-Linguistic Programming*, The Scientific Review of Mental Health Practice, 9(1).
- Passmore, J. & Rowson, T. S. (2019), *Neuro-linguistic-programming: a critical review of NLP research and the application of NLP in coaching*, International Coaching Psychology Review, 14(1), 57-69. http://centaur.reading.ac.uk/91275/
- Leite, W. L., Svinicki, M. & Shi, Y. (2010), *Attempted Validation of the Scores of the VARK*, Educational and Psychological Measurement, 70, 323-339.

## 3. Struktur repo

```text
vak-humanis/
├── AGENTS.md
├── README.md
├── plan.md
├── app.py                  # router halaman + CSS, tanpa logika skor
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
├── .streamlit/config.toml
├── assets/                 # logo.png bila tersedia (opsional)
├── data/
│   ├── soal.json
│   └── hasil.json
├── vak/
│   ├── __init__.py
│   ├── navigasi.py         # state, pengacakan, pindah soal
│   ├── scoring.py          # fungsi murni, tanpa impor streamlit
│   ├── tampilan.py         # fungsi render tiap halaman
│   └── laporan_pdf.py      # membuat PDF, mengembalikan bytes
└── tests/
    ├── test_scoring.py
    ├── test_data.py
    ├── test_pdf.py
    └── test_app.py
```

### File: `requirements.txt`

```text
streamlit>=1.40,<2
fpdf2>=2.8,<3
```

### File: `requirements-dev.txt`

```text
-r requirements.txt
pytest>=8
```

### File: `.streamlit/config.toml`

```toml
[theme]
base = "light"
primaryColor = "#0F5C63"
backgroundColor = "#FBF8F3"
secondaryBackgroundColor = "#F1EBE0"
textColor = "#22302F"

[browser]
gatherUsageStats = false
```

`.gitignore`: `.venv/`, `__pycache__/`, `.pytest_cache/`, `.streamlit/secrets.toml`, `*.pdf`, `.DS_Store`.

### File: `AGENTS.md`

```markdown
# Aturan proyek

- Ikuti plan.md. Bila ada konflik atau hal yang tidak jelas, berhenti dan tanyakan.
- Jangan mengubah data/soal.json, data/hasil.json, bobot, atau ambang skor tanpa persetujuan pemilik.
- Jangan menyimpan, mencatat ke log, atau mengirim nama dan jawaban peserta ke mana pun.
- Jangan membocorkan kunci V/A/K di layar soal: tanpa ikon, warna, label, atau atribut penanda modalitas.
- Semua teks antarmuka dalam bahasa Indonesia. Jangan mengklaim tes ini tervalidasi.
- Teks dari peserta wajib melalui html.escape() sebelum masuk ke HTML.
- Jalankan `python -m pytest -q` setelah setiap fase; jangan lanjut bila gagal.
- Jangan membuat repo GitHub atau melakukan push tanpa persetujuan eksplisit pemilik.
```

## 4. Alur layar

`beranda -> petunjuk -> soal (30 layar) -> tinjau -> hasil`

### 4.1 Beranda
- Logo `assets/logo.png` bila ada; bila tidak ada, tulis teks "Humanis". Jangan membuat logo tiruan.
- Judul: **Bagaimana cara Anda berkomunikasi?**
- Subjudul: "Kenali kecenderungan Anda dalam menerima dan menyampaikan pesan. 30 pertanyaan, sekitar 6-8 menit."
- Input opsional: nama panggilan (maksimal 40 karakter), dengan keterangan "Hanya untuk laporan Anda. Tidak disimpan."
- Pilihan konteks, wajib, bawaan `umum`: Pekerjaan (`kerja`), Belajar (`belajar`), Sehari-hari (`umum`). Ini hanya menentukan tips di hasil, tidak memengaruhi skor.
- Tombol utama: **Baca petunjuk**

### 4.2 Petunjuk (wajib dilewati sebelum tes)
Tampilkan sebagai langkah bernomor yang singkat:

1. **Siapkan 6-8 menit** di tempat yang tenang.
2. **Bagian 1 berisi 18 situasi.** Pilih satu jawaban yang paling sering Anda lakukan.
3. **Bagian 2 berisi 12 pernyataan.** Nilai dari 1 (sangat tidak sesuai) sampai 5 (sangat sesuai).
4. **Jawab sesuai kebiasaan nyata**, bukan yang menurut Anda paling baik. Ikuti respons pertama Anda.
5. **Bila dua pilihan terasa cocok**, pilih yang lebih sering terjadi.
6. **Setelah memilih, soal berikutnya muncul otomatis.** Gunakan tombol Kembali untuk mengubah jawaban.

Lalu:
- Contoh soal yang bisa dicoba dan tidak dihitung: "Pada akhir pekan, saya paling sering..." dengan pilihan "Di rumah", "Bepergian", "Berkumpul dengan teman". Contoh ini sengaja tidak terkait V-A-K.
- Kotak info: "Tidak ada jawaban benar atau salah. Arti V-A-K dijelaskan setelah tes agar tidak memengaruhi jawaban Anda."
- Kotak peringatan: "Jangan memuat ulang atau menutup halaman ini. Jawaban tidak disimpan, jadi tes akan dimulai dari awal."
- Kotak centang: "Saya memahami petunjuk dan bahwa hasil tes ini untuk refleksi diri, bukan diagnosis atau seleksi."
- Tombol **Mulai tes** aktif hanya setelah kotak dicentang.

### 4.3 Soal
- Satu soal per layar. Bagian atas menampilkan "Bagian 1 dari 2", "Soal 7 dari 30", dan bilah kemajuan.
- Pilihan berupa tombol besar selebar layar. Mengklik tombol menyimpan jawaban dan langsung pindah ke soal berikutnya.
- Untuk skala, tampilkan lima tombol dengan label lengkap: "1 - Sangat tidak sesuai", "2 - Tidak sesuai", "3 - Netral", "4 - Sesuai", "5 - Sangat sesuai".
- Saat kembali ke soal lama, jawaban yang dipilih tampil dengan `type="primary"`.
- Tombol **Kembali** tidak aktif pada soal pertama. Tampilkan **Lanjut** hanya bila soal sudah dijawab.
- Sebelum soal pertama Bagian 2, tampilkan layar jeda: "Bagian 1 selesai. Tarik napas sejenak." beserta penjelasan skala 1-5 dan tombol **Lanjut ke Bagian 2**.
- Tidak ada penghitung waktu yang terlihat. Jangan membocorkan kunci V/A/K.

### 4.4 Tinjau
- "Semua 30 pertanyaan sudah dijawab." Tombol **Lihat hasil** dan **Periksa jawaban** (kembali ke soal 1).
- Bila ada yang belum dijawab, tampilkan tombol menuju soal kosong pertama dan nonaktifkan **Lihat hasil**.

### 4.5 Hasil (urut dari atas)
1. Sapaan (bila nama diisi) dan judul kategori, misalnya "Kecenderungan utama Anda: Visual".
2. Penjelasan singkat kategori (Bagian 7).
3. Tiga batang horizontal berisi nama modalitas dan persentase. Nilai harus terbaca sebagai teks, tidak hanya dari warna.
4. Catatan kualitas jawaban, bila ada (Bagian 6).
5. Kartu untuk setiap modalitas utama: kekuatan, hal yang perlu diperhatikan, kata yang khas, tips sesuai konteks.
6. "Cara menyesuaikan diri dengan lawan bicara": tiga tab V, A, K berisi `cara_menghadapi`.
7. Expander "Bagaimana skor dihitung?": skor Bagian 1, skor Bagian 2, dan bobotnya.
8. Expander "Tentang hasil ini", berisi:
   > Hasil ini menggambarkan preferensi yang Anda laporkan saat ini dan dapat berubah menurut situasi. Model V-A-K populer dalam pelatihan NLP, tetapi riset independen umumnya tidak mendukung gagasan bahwa setiap orang memiliki satu modalitas utama yang tetap. Kuesioner ini belum divalidasi secara empiris. Gunakan sebagai bahan refleksi dan diskusi, bukan untuk seleksi, penilaian kinerja, atau diagnosis.
9. Tombol **Unduh PDF** dan **Ulangi tes** (minta konfirmasi, lalu hapus seluruh state).

## 5. Data dan navigasi

### File: `data/soal.json`

`v`, `a`, `k` adalah kunci modalitas. Kunci ini tidak boleh terlihat oleh peserta.

```json
{
  "versi": "1.0",
  "situasi": [
    {"id": "S01", "teks": "Saat melihat-lihat buku di toko, apa yang paling cepat menarik perhatian Anda?", "v": "Sampul, gambar, dan tata letak halamannya", "a": "Judul yang enak diucapkan atau ulasan yang pernah saya dengar", "k": "Rasa buku itu saat dipegang dan dibolak-balik"},
    {"id": "S02", "teks": "Seseorang menyampaikan gagasan baru kepada Anda. Apa reaksi pertama Anda?", "v": "Membayangkan gambaran besarnya di kepala", "a": "Bertanya dan membahasnya lebih lanjut", "k": "Merasakan apakah gagasan itu pas dan bisa dicoba"},
    {"id": "S03", "teks": "Saat menghadapi masalah yang rumit, apa yang paling membantu Anda?", "v": "Membuat coretan atau skema agar polanya terlihat", "a": "Membicarakannya dengan seseorang sampai jelas", "k": "Mencoba satu langkah dan merasakan hasilnya"},
    {"id": "S04", "teks": "Anda ingin meyakinkan peserta rapat atau diskusi. Cara apa yang paling sering Anda pilih?", "v": "Menunjukkan gambar, grafik, atau contoh tampilannya", "a": "Menjelaskan alasannya secara lisan dengan runtut", "k": "Mengajak mereka mencoba atau mengalami contohnya"},
    {"id": "S05", "teks": "Anda membutuhkan informasi tentang hal yang belum Anda kenal. Apa yang lebih dulu Anda lakukan?", "v": "Mencari foto, bagan, atau video contohnya", "a": "Bertanya dan menyimak penjelasan orang yang paham", "k": "Mendatangi, memegang, atau mencobanya langsung"},
    {"id": "S06", "teks": "Saat berselisih pendapat, apa yang paling Anda tangkap dari lawan bicara?", "v": "Raut wajah dan tatapan matanya", "a": "Nada suara dan pilihan katanya", "k": "Suasana tegang atau tenang yang terasa di tubuh saya"},
    {"id": "S07", "teks": "Apa yang paling membuat Anda betah mengikuti seminar atau kelas?", "v": "Slide, gambar, dan peragaan yang menarik dilihat", "a": "Gaya bicara narasumber dan tanya jawabnya", "k": "Praktik, simulasi, dan kegiatan bergerak"},
    {"id": "S08", "teks": "Kapan Anda paling merasa dihargai oleh orang terdekat?", "v": "Saat melihat wajah mereka berbinar menyambut saya", "a": "Saat mendengar ucapan terima kasih yang tulus", "k": "Saat mereka hadir dan membantu saya secara nyata"},
    {"id": "S09", "teks": "Anda baru mendapat kendaraan baru. Apa yang pertama kali Anda nikmati?", "v": "Warna, bentuk, dan tampilan bagian dalamnya", "a": "Suara mesin dan kualitas audionya", "k": "Rasa duduk, memegang kemudi, dan menjalankannya"},
    {"id": "S10", "teks": "Dalam perjalanan jauh, apa yang paling membuat Anda menikmatinya?", "v": "Pemandangan yang berganti-ganti", "a": "Obrolan, musik, atau siniar yang menemani", "k": "Tempat duduk yang nyaman dan leluasa bergerak"},
    {"id": "S11", "teks": "Apa yang biasanya terjadi saat Anda mendengar lagu yang Anda sukai?", "v": "Muncul gambaran atau adegan di kepala saya", "a": "Saya ikut bernyanyi atau menyimak lirik dan nadanya", "k": "Kaki, tangan, atau tubuh saya ikut bergerak"},
    {"id": "S12", "teks": "Bila semua kursus ini gratis, mana yang paling menarik bagi Anda?", "v": "Menggambar, desain, atau fotografi", "a": "Menyanyi, alat musik, atau siaran", "k": "Bela diri, tari, atau kerajinan tangan"},
    {"id": "S13", "teks": "Apa yang paling mudah memecah konsentrasi Anda?", "v": "Orang lalu-lalang atau meja yang berantakan", "a": "Suara percakapan atau bunyi notifikasi", "k": "Kursi yang tidak nyaman atau suhu ruangan"},
    {"id": "S14", "teks": "Saat Anda sedang kesal, tanda apa yang paling mudah dikenali?", "v": "Raut wajah dan tatapan saya berubah", "a": "Nada atau volume suara saya berubah", "k": "Tubuh saya menegang atau saya ingin bergerak pergi"},
    {"id": "S15", "teks": "Anda punya kabar gembira. Bagaimana Anda paling ingin membagikannya?", "v": "Mengirim foto atau video momennya", "a": "Menelepon dan menceritakannya", "k": "Menemui orangnya dan merayakan bersama"},
    {"id": "S16", "teks": "Seseorang menanyakan arah ke suatu tempat. Apa yang paling alami Anda lakukan?", "v": "Menggambar denah atau menunjukkan peta", "a": "Menyebutkan urutan jalan dan belokannya", "k": "Mengantarnya atau berjalan bersama sebagian jalan"},
    {"id": "S17", "teks": "Sehari setelah berkenalan dengan seseorang, apa yang paling Anda ingat?", "v": "Wajah atau penampilannya", "a": "Suara atau hal yang ia katakan", "k": "Rasa nyaman atau kegiatan saat bersamanya"},
    {"id": "S18", "teks": "Anda menerima tugas baru. Instruksi seperti apa yang paling jelas bagi Anda?", "v": "Ada contoh jadi, gambar, atau diagram alurnya", "a": "Dijelaskan secara lisan dan saya bisa bertanya", "k": "Dipandu sambil langsung mempraktikkannya"}
  ],
  "pernyataan": [
    {"id": "P01", "modalitas": "v", "teks": "Saya lebih cepat menangkap maksud seseorang bila ia menunjukkan gambar atau contoh."},
    {"id": "P02", "modalitas": "a", "teks": "Saya cepat menyadari perubahan nada suara lawan bicara."},
    {"id": "P03", "modalitas": "k", "teks": "Saya baru benar-benar paham penjelasan seseorang setelah mencobanya sendiri."},
    {"id": "P04", "modalitas": "v", "teks": "Saat bicara, saya sering memakai ungkapan seperti \"kelihatannya\" atau \"gambarannya begini\"."},
    {"id": "P05", "modalitas": "a", "teks": "Saat bicara, saya sering memakai ungkapan seperti \"kedengarannya\" atau \"coba ceritakan\"."},
    {"id": "P06", "modalitas": "k", "teks": "Saat bicara, saya sering memakai ungkapan seperti \"rasanya\" atau \"kita jalani dulu\"."},
    {"id": "P07", "modalitas": "v", "teks": "Saat menyimak cerita, saya melihat adegannya di dalam pikiran."},
    {"id": "P08", "modalitas": "a", "teks": "Saya lebih mudah mengingat pesan yang dibahas secara lisan."},
    {"id": "P09", "modalitas": "k", "teks": "Saya banyak menggerakkan tangan atau tubuh saat menjelaskan sesuatu."},
    {"id": "P10", "modalitas": "v", "teks": "Saya perlu melihat wajah lawan bicara agar yakin memahami maksudnya."},
    {"id": "P11", "modalitas": "a", "teks": "Untuk urusan penting, saya lebih suka menelepon atau berbincang."},
    {"id": "P12", "modalitas": "k", "teks": "Tubuh saya cepat merasakan suasana nyaman atau tegang dalam percakapan."}
  ]
}
```

### File: `data/hasil.json`

```json
{
  "v": {
    "nama": "Visual",
    "ringkas": "Anda cenderung menangkap dan menyampaikan pesan melalui apa yang terlihat: gambar, warna, ekspresi, dan susunan.",
    "kekuatan": ["Mudah menangkap gambaran besar dan pola", "Peka terhadap ekspresi wajah dan gestur", "Terbantu menjelaskan ide lewat contoh, skema, atau tampilan"],
    "perhatian": ["Penjelasan lisan yang panjang bisa terasa melelahkan", "Pesan bisa terlewat bila hanya disampaikan lewat suara"],
    "kata_khas": ["terlihat", "gambaran", "jelas", "sudut pandang", "fokus"],
    "tips": {
      "kerja": ["Minta bahan tertulis atau diagram sebelum rapat.", "Catat keputusan dalam bagan sederhana, lalu konfirmasikan secara lisan."],
      "belajar": ["Ubah catatan menjadi peta konsep atau tabel.", "Setelah melihat materi, jelaskan ulang dengan kata-kata sendiri."],
      "umum": ["Pilih tatap muka atau panggilan video untuk pembicaraan penting.", "Bila belum jelas, minta contoh atau gambarkan pemahaman Anda."]
    },
    "cara_menghadapi": ["Tunjukkan gambar, contoh, atau tulisan singkat.", "Jaga kontak mata dan ekspresi yang ramah.", "Mulai dari gambaran besar, lalu masuk ke rincian."]
  },
  "a": {
    "nama": "Auditori",
    "ringkas": "Anda cenderung menangkap dan menyampaikan pesan melalui apa yang terdengar: percakapan, nada suara, dan pilihan kata.",
    "kekuatan": ["Nyaman berdiskusi dan bertanya jawab", "Peka terhadap nada suara dan pilihan kata", "Terbantu menata pikiran dengan membicarakannya"],
    "perhatian": ["Suara bising mudah mengganggu", "Nada bicara orang lain bisa lebih membekas daripada isi pesannya"],
    "kata_khas": ["terdengar", "cerita", "bunyinya", "senada", "bicarakan"],
    "tips": {
      "kerja": ["Bahas hal rumit lewat percakapan singkat, lalu tulis kesimpulannya.", "Ulangi instruksi dengan kata-kata sendiri untuk memastikan."],
      "belajar": ["Belajar lewat diskusi atau menjelaskan materi kepada teman.", "Rekam ringkasan suara, lalu lengkapi dengan catatan."],
      "umum": ["Pilih tempat yang tenang untuk pembicaraan penting.", "Bila nada seseorang mengganggu Anda, tanyakan dulu maksudnya."]
    },
    "cara_menghadapi": ["Beri waktu untuk berdiskusi dan bertanya.", "Perhatikan nada, tempo, dan pilihan kata Anda.", "Sampaikan poin secara runtut dan rangkum secara lisan."]
  },
  "k": {
    "nama": "Kinestetik",
    "ringkas": "Anda cenderung menangkap dan menyampaikan pesan melalui pengalaman: mencoba, bergerak, dan merasakan suasana.",
    "kekuatan": ["Cepat memahami lewat praktik", "Peka terhadap suasana dan kenyamanan lawan bicara", "Mampu membuat ide terasa nyata lewat tindakan"],
    "perhatian": ["Duduk menyimak terlalu lama bisa terasa berat", "Keputusan bisa terlalu mengandalkan rasa bila data tidak dicek"],
    "kata_khas": ["terasa", "pegang", "coba", "langkah", "nyaman"],
    "tips": {
      "kerja": ["Usulkan simulasi atau uji coba kecil sebelum memutuskan.", "Cek rasa Anda dengan satu atau dua data pendukung."],
      "belajar": ["Belajar dalam sesi pendek yang diselingi gerak dan latihan soal.", "Cari contoh nyata atau praktik untuk setiap konsep."],
      "umum": ["Bicarakan hal penting sambil berjalan santai bila memungkinkan.", "Sebutkan apa yang Anda rasakan agar orang lain tidak menebak."]
    },
    "cara_menghadapi": ["Ajak mencoba, mempraktikkan, atau memberi contoh nyata.", "Beri jeda dan jangan terburu-buru.", "Bangun suasana nyaman sebelum masuk ke inti."]
  }
}
```

### File: `vak/navigasi.py`

```python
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
```

Catatan penting untuk Streamlit:
- Nilai widget hilang ketika widget tidak dirender. Karena itu, salin nama dan konteks ke `st.session_state.nama` dan `st.session_state.konteks` saat meninggalkan beranda. Gunakan key widget yang berbeda (`w_nama`, `w_konteks`).
- Beri setiap tombol jawaban key `f"{id_soal}_{urutan_tampil}"`. Jangan memasukkan huruf v/a/k ke key, karena key muncul sebagai kelas CSS di halaman.

## 6. Skor

Rumus, untuk setiap modalitas m:

- **Bagian 1:** `P1 = jumlah pilihan m / 18 x 100`
- **Bagian 2:** `P2 = jumlah nilai m / jumlah seluruh nilai x 100`
- **Skor akhir:** `0,6 x P1 + 0,4 x P2`. Bobot mengikuti jumlah soal (18 dan 12 dari 30).

Kategori, dengan skor terurut s1 >= s2 >= s3 dan ambang 12 poin:

| Urutan cek | Syarat | Kategori |
|---|---|---|
| 1 | s1 - s2 >= 12 | `tunggal` |
| 2 | s2 - s3 >= 12 | `ganda` |
| 3 | s1 - s3 >= 12 | `cenderung` |
| 4 | selain itu | `seimbang` |

Ambang 12 poin adalah keputusan desain, kira-kira setara satu simpangan baku selisih dua skor bila peserta menjawab secara acak. Ambang ini bukan norma populasi.

### File: `vak/scoring.py`

```python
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
```

Teks catatan kualitas, dengan nada netral dan tidak menyalahkan:

| Kode | Teks |
|---|---|
| `terlalu_cepat` | "Tes selesai sangat cepat. Bila tadi terburu-buru, coba ulangi dengan santai agar hasilnya lebih menggambarkan Anda." |
| `jawaban_seragam` | "Semua pernyataan di Bagian 2 mendapat nilai yang sama, sehingga hasil ini terutama ditentukan oleh Bagian 1." |
| `kurang_selaras` | "Kedua bagian tes menunjukkan kecenderungan yang berbeda. Baca hasil ini sebagai gambaran awal; gaya Anda mungkin berubah menurut situasi." |

## 7. Teks kategori

`{X}` dan `{Y}` adalah nama modalitas utama.

| Kategori | Judul | Penjelasan |
|---|---|---|
| `tunggal` | Kecenderungan utama Anda: {X} | "Jawaban Anda cukup konsisten mengarah ke {X}. Anda tetap memakai dua modalitas lainnya, hanya lebih jarang." |
| `ganda` | Perpaduan {X} dan {Y} | "Anda nyaman memakai {X} dan {Y}, dan dapat berganti sesuai situasi." |
| `cenderung` | Sedikit condong ke {X} | "Ada kecondongan ringan ke {X}, tetapi jaraknya tipis. Anda cukup luwes memakai ketiganya." |
| `seimbang` | Profil seimbang | "Ketiga modalitas Anda hampir setara. Anda cenderung menyesuaikan cara berkomunikasi dengan situasi dan lawan bicara." |

Kartu modalitas utama: `tunggal` dan `cenderung` menampilkan satu kartu, `ganda` dua kartu. `seimbang` menampilkan ketiganya dalam bentuk ringkas (ringkasan dan tips saja).

## 8. Desain visual

Arah: profesional-hangat, lapang, dan tenang, seperti lembar kerja pelatihan yang dirancang baik.

| Peran | Warna |
|---|---|
| Utama | `#0F5C63` |
| Latar / permukaan | `#FBF8F3` / `#FFFFFF` |
| Teks / teks sekunder | `#22302F` / `#55625F` |
| Visual | `#1F5FA8` |
| Auditori | `#A84A08` |
| Kinestetik | `#1E7B57` |

Palet ini adalah usulan, bukan warna resmi Humanis. Simpan semuanya sebagai konstanta di satu tempat agar mudah diganti.

- `st.set_page_config(layout="centered")`, lebar konten maksimal sekitar 720px.
- Font sans bawaan Streamlit. Teks soal 24-28px, isi minimal 16px.
- Tombol jawaban: lebar penuh, tinggi minimal 56px, rata kiri, sudut 12px, fokus keyboard terlihat jelas.
- Warna V/A/K **hanya** muncul di halaman hasil dan PDF.
- Hindari gradien, animasi berlebihan, balon, dan emoji sebagai ikon.
- Harus nyaman di layar 360px tanpa gulir horizontal. Kontras teks minimal 4,5:1.
- CSS khusus dikumpulkan dalam satu fungsi `pasang_css()`. Utamakan `st.container(key=...)` dan kelas `.st-key-...` daripada kelas internal Streamlit yang mudah berubah.

## 9. Laporan PDF

`buat_pdf(nama, konteks, hasil, teks_hasil, tanggal) -> bytes` memakai fpdf2, format A4, maksimal 2 halaman.

- Isi: identitas Humanis, nama (bila ada), tanggal, kategori dan penjelasan, tiga batang skor, kartu modalitas utama, tips, cara menghadapi tiap modalitas, catatan kualitas, dan teks "Tentang hasil ini".
- Gunakan font inti Helvetica. Font ini hanya mendukung Latin-1, jadi bersihkan semua teks dengan `teks.encode("latin-1", "replace").decode("latin-1")` agar nama beraksara lain atau emoji tidak menyebabkan error.
- Kembalikan `bytes(pdf.output())`. Jangan menulis ke disk.
- Nama berkas: `Profil-Komunikasi-VAK.pdf`, tanpa nama peserta.
- Tanggal memakai `ZoneInfo("Asia/Jakarta")` karena server Streamlit memakai UTC. Tulis nama bulan dalam bahasa Indonesia lewat daftar manual, bukan `locale`.

## 10. Fase pengerjaan

**Fase 0: Fondasi.** Buat struktur repo, venv, dan salin semua berkas yang isinya lengkap di dokumen ini. `git init -b main`.
*Selesai bila:* dependensi terpasang dan kedua JSON terbaca.

**Fase 1: Data dan skor.** Salin `scoring.py`, `test_scoring.py`, dan `test_data.py`.
*Selesai bila:* semua tes lulus.

**Fase 2: Alur tes.** Bangun `app.py`, beranda, petunjuk, soal, layar jeda, dan tinjau.
*Selesai bila:* 30 soal bisa diisi, tombol Kembali mempertahankan jawaban, dan Mulai tes terkunci sebelum kotak dicentang.

**Fase 3: Hasil dan PDF.** Bangun halaman hasil dan `laporan_pdf.py`.
*Selesai bila:* keempat kategori tampil benar, dan PDF terbuka tanpa teks terpotong untuk nama kosong, nama 40 karakter, dan nama berisi emoji.

**Fase 4: Poles tampilan.** Terapkan Bagian 8, lalu periksa pada lebar 360px, 768px, dan 1280px.

**Fase 5: Tes menyeluruh.** Tulis `test_app.py` dengan `streamlit.testing.v1.AppTest`: jalankan dari beranda sampai hasil, uji Kembali, uji Ulangi, dan pastikan tidak ada exception. Tulis `README.md` (tujuan, cara menjalankan, metodologi, batasan, rujukan).

**Fase 6: Publikasi.** Ikuti Bagian 12. **Berhenti dan minta persetujuan pemilik sebelum push.**

Buat satu commit di akhir setiap fase.

## 11. Tes

### File: `tests/test_scoring.py`

```python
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
```

### File: `tests/test_data.py`

```python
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
```

`test_pdf.py` minimal memeriksa: keluaran diawali `b"%PDF"`; nama kosong, nama 40 karakter, dan nama berisi emoji tidak error; jumlah halaman paling banyak 2.

## 12. Publikasi

1. Pastikan `python -m pytest -q` lulus dan `streamlit run app.py` berjalan.
2. Tanyakan kepada pemilik apakah repo dibuat publik atau privat. Pada repo publik, kunci soal dapat dilihat siapa saja.
3. Setelah disetujui, dan bila `gh` sudah login sebagai FajarWibisono:
   ```bash
   gh repo create FajarWibisono/vak-humanis --public --source=. --remote=origin --push
   ```
   Ganti `--public` dengan `--private` bila diminta. Tanpa `gh`, minta pemilik membuat repo kosong di GitHub, lalu jalankan `git remote add origin` dan `git push -u origin main`.
4. Langkah pemilik di https://share.streamlit.io: masuk dengan akun GitHub FajarWibisono, pilih **Create app**, lalu isi repo `FajarWibisono/vak-humanis`, branch `main`, berkas `app.py`. Pada pengaturan lanjutan pilih Python 3.12. Tidak ada secrets yang diperlukan.
5. Uji tautan publik dari ponsel: isi satu tes penuh dan unduh PDF.

## 13. Kriteria penerimaan

- [ ] Petunjuk selalu muncul sebelum tes dan tidak bisa dilewati.
- [ ] 30 soal tampil satu per satu, dan urutan pilihan berbeda antar sesi.
- [ ] Tidak ada petunjuk V/A/K di layar soal, termasuk di key tombol.
- [ ] Kembali, mengubah jawaban, dan mengulang tes berfungsi benar.
- [ ] Keempat kategori dan ketiga catatan kualitas tampil benar.
- [ ] Persentase selalu berjumlah 100.
- [ ] PDF terunduh dan terbaca di ponsel.
- [ ] Batasan hasil tampil di aplikasi dan PDF.
- [ ] Tidak ada data peserta yang disimpan atau masuk log.
- [ ] Semua tes lulus dan aplikasi berjalan di Streamlit Community Cloud.
