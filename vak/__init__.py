"""Paket vak: logika, tampilan, dan laporan aplikasi Profil Komunikasi V-A-K."""

# Palet desain (Bagian 8 plan.md). Satu-satunya tempat warna didefinisikan
# agar mudah diganti. Warna V/A/K hanya dipakai di halaman hasil dan PDF.
WARNA = {
    "utama": "#0F5C63",
    "latar": "#FBF8F3",
    "permukaan": "#FFFFFF",
    "teks": "#22302F",
    "teks_sekunder": "#55625F",
    "visual": "#1F5FA8",
    "auditori": "#A84A08",
    "kinestetik": "#1E7B57",
}

WARNA_MODALITAS = {
    "v": WARNA["visual"],
    "a": WARNA["auditori"],
    "k": WARNA["kinestetik"],
}
