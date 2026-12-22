"""Fungsi render tiap halaman dan CSS. Tanpa logika skor di sini."""
import html
from pathlib import Path

import streamlit as st

from vak import WARNA, WARNA_MODALITAS
from vak import navigasi
from vak.laporan_pdf import (
    TEKS_CATATAN,
    TEKS_TENTANG_HASIL,
    buat_pdf,
    judul_kategori,
    kartu_utama,
    penjelasan_kategori,
)
from vak.scoring import MODALITAS, bulatkan, hitung

ASSETS = Path(__file__).resolve().parent.parent / "assets"

KONTEKS = [("kerja", "Pekerjaan"), ("belajar", "Belajar"), ("umum", "Sehari-hari")]

LABEL_SKALA = {
    1: "1 - Sangat tidak sesuai",
    2: "2 - Tidak sesuai",
    3: "3 - Netral",
    4: "4 - Sesuai",
    5: "5 - Sangat sesuai",
}


def pasang_css() -> None:
    st.markdown(
        f"""
        <style>
        .block-container {{
            max-width: 720px;
            padding-top: 2rem;
            padding-bottom: 4rem;
        }}
        .stApp {{
            background-color: {WARNA["latar"]};
            color: {WARNA["teks"]};
        }}
        .soal-teks {{
            font-size: 26px;
            line-height: 1.45;
            color: {WARNA["teks"]};
            margin: 0.5rem 0 1.5rem;
        }}
        .st-key-opsi button {{
            width: 100%;
            min-height: 56px;
            border-radius: 12px;
            text-align: left;
            justify-content: flex-start;
        }}
        .st-key-opsi button p {{
            text-align: left;
            width: 100%;
        }}
        .baris-batang {{
            display: flex;
            align-items: center;
            gap: 12px;
            margin: 10px 0;
        }}
        .baris-batang .label {{
            width: 90px;
            font-weight: 600;
            color: {WARNA["teks"]};
        }}
        .baris-batang .batang {{
            flex: 1;
            background: #EDE8DC;
            border-radius: 6px;
            height: 18px;
            overflow: hidden;
        }}
        .baris-batang .isi {{
            height: 100%;
            border-radius: 6px;
        }}
        .baris-batang .persen {{
            width: 44px;
            text-align: right;
            font-weight: 600;
            color: {WARNA["teks"]};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _dari_beranda() -> None:
    st.session_state.nama = (st.session_state.get("w_nama") or "").strip()
    st.session_state.konteks = st.session_state.get("w_konteks") or "umum"
    navigasi.ke("petunjuk")


def _lanjut_bagian2() -> None:
    st.session_state.jeda_dilihat = True


def _lanjut(indeks: int) -> None:
    if indeks + 1 < len(st.session_state.urutan):
        navigasi.ke_soal(indeks + 1)
    else:
        navigasi.ke("tinjau")


def _minta_ulang() -> None:
    st.session_state.konfirmasi_ulang = True


def _batal_ulang() -> None:
    st.session_state.konfirmasi_ulang = False


def beranda() -> None:
    if (ASSETS / "logo.png").exists():
        st.image(str(ASSETS / "logo.png"), width=140)
    else:
        st.markdown("#### Humanis")
    st.title("Bagaimana cara Anda berkomunikasi?")
    st.write(
        "Kenali kecenderungan Anda dalam menerima dan menyampaikan pesan. "
        "30 pertanyaan, sekitar 6-8 menit."
    )
    st.text_input(
        "Nama panggilan (opsional)",
        max_chars=40,
        key="w_nama",
        help="Hanya untuk laporan Anda. Tidak disimpan.",
    )
    st.selectbox(
        "Konteks",
        options=[k for k, _ in KONTEKS],
        format_func=dict(KONTEKS).get,
        index=2,
        key="w_konteks",
        help="Hanya menentukan tips di hasil, tidak memengaruhi skor.",
    )
    st.button("Baca petunjuk", type="primary", key="baca_petunjuk", on_click=_dari_beranda)


def petunjuk() -> None:
    st.title("Petunjuk")
    st.markdown(
        "1. **Siapkan 6-8 menit** di tempat yang tenang.\n\n"
        "2. **Bagian 1 berisi 18 situasi.** Pilih satu jawaban yang paling sering Anda lakukan.\n\n"
        "3. **Bagian 2 berisi 12 pernyataan.** Nilai dari 1 (sangat tidak sesuai) sampai 5 (sangat sesuai).\n\n"
        "4. **Jawab sesuai kebiasaan nyata**, bukan yang menurut Anda paling baik. Ikuti respons pertama Anda.\n\n"
        "5. **Bila dua pilihan terasa cocok**, pilih yang lebih sering terjadi.\n\n"
        "6. **Setelah memilih, soal berikutnya muncul otomatis.** Gunakan tombol Kembali untuk mengubah jawaban."
    )
    st.markdown("#### Contoh soal")
    st.write("Pada akhir pekan, saya paling sering...")
    st.button("Di rumah", key="contoh_a")
    st.button("Bepergian", key="contoh_b")
    st.button("Berkumpul dengan teman", key="contoh_c")
    st.info(
        "Tidak ada jawaban benar atau salah. Arti V-A-K dijelaskan setelah tes "
        "agar tidak memengaruhi jawaban Anda."
    )
    st.warning(
        "Jangan memuat ulang atau menutup halaman ini. Jawaban tidak disimpan, "
        "jadi tes akan dimulai dari awal."
    )
    paham = st.checkbox(
        "Saya memahami petunjuk dan bahwa hasil tes ini untuk refleksi diri, "
        "bukan diagnosis atau seleksi.",
        key="paham",
    )
    st.button(
        "Mulai tes",
        type="primary",
        key="mulai",
        disabled=not paham,
        on_click=navigasi.mulai_tes,
    )


def _jeda() -> None:
    st.markdown("### Bagian 1 selesai")
    st.write("Tarik napas sejenak.")
    st.write(
        "Untuk 12 pernyataan berikut, nilai seberapa sesuai pernyataan dengan Anda, "
        "dari 1 (sangat tidak sesuai) sampai 5 (sangat sesuai)."
    )
    st.button(
        "Lanjut ke Bagian 2",
        type="primary",
        key="lanjut_bagian2",
        on_click=_lanjut_bagian2,
    )


def soal() -> None:
    s = st.session_state
    urutan = s.urutan
    indeks = s.indeks

    if indeks >= 18 and not s.jeda_dilihat:
        _jeda()
        return

    item = urutan[indeks]
    bagian = 1 if indeks < 18 else 2
    st.markdown(f"**Bagian {bagian} dari 2** · Soal {indeks + 1} dari 30")
    st.progress((indeks + 1) / 30)
    st.markdown(
        f'<div class="soal-teks">{html.escape(item["teks"])}</div>',
        unsafe_allow_html=True,
    )

    terpilih = s.jawaban.get(item["id"])
    with st.container(key="opsi"):
        if item["jenis"] == "situasi":
            for j, (modal, teks) in enumerate(item["pilihan"]):
                st.button(
                    teks,
                    key=f"{item['id']}_{j}",
                    type="primary" if modal == terpilih else "secondary",
                    use_container_width=True,
                    on_click=navigasi.jawab,
                    args=(indeks, modal),
                )
        else:
            for nilai in range(1, 6):
                st.button(
                    LABEL_SKALA[nilai],
                    key=f"{item['id']}_{nilai}",
                    type="primary" if nilai == terpilih else "secondary",
                    use_container_width=True,
                    on_click=navigasi.jawab,
                    args=(indeks, nilai),
                )

    k1, k2 = st.columns(2)
    k1.button(
        "Kembali",
        key="kembali",
        disabled=indeks == 0,
        on_click=navigasi.ke_soal,
        args=(indeks - 1,),
    )
    if terpilih is not None:
        k2.button("Lanjut", key="lanjut", on_click=_lanjut, args=(indeks,))


def tinjau() -> None:
    s = st.session_state
    urutan = s.urutan
    kosong = [i for i in range(len(urutan)) if urutan[i]["id"] not in s.jawaban]
    st.title("Tinjau jawaban")
    if not kosong:
        st.write("Semua 30 pertanyaan sudah dijawab.")
        st.button("Lihat hasil", type="primary", key="lihat_hasil", on_click=navigasi.selesai)
        st.button("Periksa jawaban", key="periksa", on_click=navigasi.ke_soal, args=(0,))
    else:
        st.write(f"Masih ada {len(kosong)} pertanyaan yang belum dijawab.")
        st.button(
            f"Lanjut ke soal {kosong[0] + 1}",
            key="ke_kosong",
            on_click=navigasi.ke_soal,
            args=(kosong[0],),
        )
        st.button("Lihat hasil", key="lihat_hasil_off", disabled=True)


def _kartu_hasil(detail: dict, konteks: str, ringkas: bool, m: str) -> None:
    warna = WARNA_MODALITAS[m]
    with st.container(border=True):
        st.markdown(
            f'<span style="font-weight:700;font-size:1.15rem;color:{warna};">'
            f"{html.escape(detail['nama'])}</span>",
            unsafe_allow_html=True,
        )
        st.write(detail["ringkas"])
        tips = detail["tips"].get(konteks, detail["tips"]["umum"])
        if ringkas:
            st.markdown("**Tips**")
            for b in tips:
                st.write(f"- {b}")
            return
        st.markdown("**Kekuatan**")
        for b in detail["kekuatan"]:
            st.write(f"- {b}")
        st.markdown("**Hal yang perlu diperhatikan**")
        for b in detail["perhatian"]:
            st.write(f"- {b}")
        st.markdown(f"**Kata yang khas**: {', '.join(detail['kata_khas'])}")
        st.markdown("**Tips**")
        for b in tips:
            st.write(f"- {b}")


def hasil() -> None:
    s = st.session_state
    if len(s.jawaban) < len(s.urutan):
        navigasi.ke("tinjau")
        st.rerun()

    soal_data = navigasi.muat("soal.json")
    teks_hasil = navigasi.muat("hasil.json")
    hasil_obj = hitung(soal_data, s.jawaban, s.durasi)
    bulat = bulatkan(hasil_obj.skor)

    judul = judul_kategori(hasil_obj.kategori, hasil_obj.utama, teks_hasil)
    if s.nama:
        st.markdown(f"### Halo, {html.escape(s.nama)}!")
    st.markdown(f"## {html.escape(judul)}")
    st.write(penjelasan_kategori(hasil_obj.kategori, hasil_obj.utama, teks_hasil))

    for m in MODALITAS:
        pct = bulat[m]
        warna = WARNA_MODALITAS[m]
        nama = html.escape(teks_hasil[m]["nama"])
        st.markdown(
            f'<div class="baris-batang">'
            f'<div class="label">{nama}</div>'
            f'<div class="batang"><div class="isi" style="width:{pct}%;background:{warna};"></div></div>'
            f'<div class="persen">{pct}%</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    for kode in hasil_obj.catatan:
        st.info(TEKS_CATATAN[kode])

    for m, ringkas in kartu_utama(hasil_obj.kategori, hasil_obj.utama):
        _kartu_hasil(teks_hasil[m], s.konteks, ringkas, m)

    st.markdown("#### Cara menyesuaikan diri dengan lawan bicara")
    tabs = st.tabs([teks_hasil[m]["nama"] for m in MODALITAS])
    for m, t in zip(MODALITAS, tabs):
        with t:
            for baris in teks_hasil[m]["cara_menghadapi"]:
                st.write(f"- {baris}")

    with st.expander("Bagaimana skor dihitung?"):
        st.write(
            "Skor akhir = 0,6 × Bagian 1 + 0,4 × Bagian 2. "
            "Bobot mengikuti jumlah soal (18 dan 12 dari 30)."
        )
        for m in MODALITAS:
            st.write(
                f"{teks_hasil[m]['nama']}: Bagian 1 {hasil_obj.situasi[m]:.0f}%, "
                f"Bagian 2 {hasil_obj.pernyataan[m]:.0f}%, skor akhir {bulat[m]}%"
            )

    with st.expander("Tentang hasil ini"):
        st.write(TEKS_TENTANG_HASIL)

    st.download_button(
        "Unduh PDF",
        data=buat_pdf(s.nama, s.konteks, hasil_obj, teks_hasil),
        file_name="Profil-Komunikasi-VAK.pdf",
        mime="application/pdf",
        key="unduh_pdf",
    )

    if not s.get("konfirmasi_ulang"):
        st.button("Ulangi tes", key="ulangi", on_click=_minta_ulang)
    else:
        st.warning("Jawaban Anda akan dihapus dan tes dimulai dari awal.")
        c1, c2 = st.columns(2)
        c1.button("Ya, ulangi", key="ya_ulang", on_click=navigasi.ulangi)
        c2.button("Batal", key="batal_ulang", on_click=_batal_ulang)
