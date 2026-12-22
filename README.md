# Profil Komunikasi V-A-K (Humanis)

Aplikasi web sederhana untuk membantu seseorang mengenali kecenderungan modalitas
komunikasinya: Visual, Auditori, atau Kinestetik.

## Tujuan

Membantu peserta pelatihan, pelajar/mahasiswa, dan masyarakat umum mengenali cara
mereka menerima dan menyampaikan pesan, sebagai bahan refleksi diri.

## Cara menjalankan

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
streamlit run app.py
```

Untuk menjalankan tes:

```bash
python -m pytest -q
```

## Metodologi

- 30 butir: 18 situasi (pilih satu) + 12 pernyataan (skala 1-5).
- Urutan soal dan pilihan diacak per peserta agar tidak ada pola A/B/C yang tetap.
- Skor akhir = 0,6 × Bagian 1 + 0,4 × Bagian 2, mengikuti jumlah soal tiap bagian.
- Kategori ditentukan dari selisih skor (ambang 12 poin): `tunggal`, `ganda`,
  `cenderung`, atau `seimbang`.
- Tidak ada data peserta yang disimpan; jawaban hanya hidup di sesi browser.

## Batasan

Model V-A-K populer dalam pelatihan NLP, tetapi riset independen umumnya tidak
mendukung gagasan bahwa setiap orang memiliki satu "modalitas utama" yang tetap.
Kuesioner ini belum melalui uji validitas dan reliabilitas empiris. Gunakan istilah
"preferensi" dan "kecenderungan", bukan "tipe" atau "diagnosis". Hasil tidak untuk
seleksi, promosi, penilaian kinerja, atau diagnosis.

## Rujukan

- Sharpley, C. F. (1984, 1987), *Journal of Counseling Psychology*: tinjauan atas
  *preferred representational system*.
- Witkowski, T. (2012), *A Review of Research Findings on Neuro-Linguistic
  Programming*, The Scientific Review of Mental Health Practice, 9(1).
- Passmore, J. & Rowson, T. S. (2019), *Neuro-linguistic-programming: a critical
  review of NLP research and the application of NLP in coaching*, International
  Coaching Psychology Review, 14(1), 57-69. http://centaur.reading.ac.uk/91275/
- Leite, W. L., Svinicki, M. & Shi, Y. (2010), *Attempted Validation of the Scores
  of the VARK*, Educational and Psychological Measurement, 70, 323-339.
