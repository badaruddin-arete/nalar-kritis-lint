from __future__ import annotations

import pytest

from nalar_kritis.inti.analisis import periksa
from nalar_kritis.inti.aturan import ATURAN, _ringkas, jaccard, kata_isi
from nalar_kritis.inti.model import Keparahan


def _kode(teks: str) -> list[str]:
    return [t.kode for t in periksa(teks).temuan]


def test_katalog_lengkap_dan_konsisten() -> None:
    assert list(ATURAN) == [f"NK{n}" for n in range(101, 116)]
    nama = [a.nama for a in ATURAN.values()]
    assert len(set(nama)) == len(nama)
    for kode in ("NK109", "NK110", "NK111", "NK112"):
        assert ATURAN[kode].keparahan is Keparahan.SARAN


def test_nk101_tanpa_klaim() -> None:
    assert "NK101" in _kode("Langit biru. Laut juga biru.")
    assert "NK101" not in _kode("Sekolah sebaiknya libur.")
    assert periksa("").temuan == ()


def test_nk102_tesis_hanya_di_paragraf_isi() -> None:
    teks = "Ada cerita.\n\nSekolah harus libur.\n\nCerita selesai."
    assert "NK102" in _kode(teks)
    assert "NK102" not in _kode("Sekolah harus libur.\n\nCerita selesai.")


def test_nk103_klaim_tanpa_data_di_paragraf_isi() -> None:
    teks = "Menurut saya, sekolah perlu libur.\n\nSekolah harus libur. Itu bagus.\n\nJadi, libur perlu."
    assert "NK103" in _kode(teks)


def test_nk104_data_tanpa_jaminan() -> None:
    teks = "Menurut saya, sekolah perlu libur.\n\nSekolah harus libur. Misalnya, siswa lelah.\n\nJadi, libur perlu."
    kode = _kode(teks)
    assert "NK104" in kode
    assert "NK103" not in kode
    teks_lengkap = teks.replace("siswa lelah.", "siswa lelah. Artinya, istirahat perlu.")
    assert "NK104" not in _kode(teks_lengkap)


def test_nk105_tanpa_sanggahan() -> None:
    teks = "Menurut saya, A benar. Misalnya, B terjadi. Artinya, istirahat penting. Jadi, A benar."
    assert "NK105" in _kode(teks)
    assert "NK105" not in _kode(teks + " Namun, ada yang berpendapat libur merugikan.")
    assert "NK105" not in _kode("Menurut saya, sekolah perlu libur.")


def test_nk106_kontra_tidak_dibantah() -> None:
    assert "NK106" in _kode(
        "Menurut saya, sekolah perlu libur. Ada yang berpendapat libur merugikan."
    )
    assert "NK106" not in _kode(
        "Menurut saya, sekolah perlu libur. Ada yang berpendapat libur merugikan. Namun, pendapat itu keliru."
    )
    assert "NK106" not in _kode(
        "Menurut saya, sekolah perlu libur. Memang libur mahal, tetapi perlu. Meskipun demikian, libur penting."
    )


def test_nk106_bantahan_di_paragraf_lain_tidak_dihitung() -> None:
    assert "NK106" in _kode(
        "Menurut saya, sekolah perlu libur. Ada yang berpendapat libur merugikan.\n\nNamun, pendapat itu keliru."
    )


def test_nk107_generalisasi_mutlak() -> None:
    temuan = periksa("Ponsel selalu harus dilarang.").temuan
    nk107 = [t for t in temuan if t.kode == "NK107"]
    assert nk107
    assert nk107[0].mulai.kolom == 8
    assert "NK107" not in _kode("Ponsel selalu harus dilarang, setidaknya di kelas.")
    assert "NK107" not in _kode("Langit selalu biru.")


def test_nk108_sumber_kabur() -> None:
    assert "NK108" in _kode("Katanya sekolah harus libur.")
    assert "NK108" in _kode("Penelitian membuktikan bahwa siswa lelah.")
    assert "NK108" not in _kode("Penelitian BPS (2023) membuktikan bahwa siswa lelah.")
    assert "NK108" not in _kode("Penelitian dari Universitas Jambi membuktikan bahwa siswa lelah.")


@pytest.mark.parametrize(
    ("kalimat", "kode"),
    [
        ("Semua orang juga setuju, jadi kebijakan ini benar.", "NK109"),
        ("Hanya ada dua pilihan: libur atau sekolah.", "NK110"),
        ("Kalau tidak dilarang, berarti sekolah lalai.", "NK110"),
        ("Satu-satunya jalan adalah melarang ponsel.", "NK110"),
        ("Lama-kelamaan sekolah akan hancur.", "NK111"),
        ("Jika dibiarkan, siswa akan malas dan akhirnya gagal.", "NK111"),
        ("Pendapat itu tidak perlu didengar.", "NK112"),
        ("Dia kan hanya seorang lulusan SMA.", "NK112"),
    ],
)
def test_sesat_pikir(kalimat: str, kode: str) -> None:
    assert kode in _kode(kalimat)


def test_nk113_penalaran_melingkar() -> None:
    teks = "Literasi digital penting bagi siswa. Hal ini karena literasi digital merupakan hal penting bagi siswa."
    assert "NK113" in _kode(teks)
    beda = "Literasi digital penting bagi siswa. Hal ini karena hoaks menyebar cepat di grup kelas."
    assert "NK113" not in _kode(beda)


def test_kata_isi_dan_jaccard() -> None:
    isi = kata_isi("Sekolahnya harus membatasi ponsel di kelas", frozenset({"harus", "di"}))
    assert isi == frozenset({"sekolah", "membatasi", "ponsel", "kelas"})
    assert jaccard(frozenset(), frozenset()) == 0.0
    assert jaccard(frozenset({"a", "b"}), frozenset({"b", "c"})) == pytest.approx(1 / 3)


def test_nk114_kalimat_panjang() -> None:
    assert "NK114" in _kode(" ".join(["kata"] * 41) + ".")
    assert "NK114" not in _kode(" ".join(["kata"] * 40) + ".")


def test_nk115_penutup_tanpa_simpulan() -> None:
    assert "NK115" in _kode(
        "Menurut saya, sekolah perlu libur.\n\nMisalnya, siswa lelah.\n\nLangit biru."
    )
    assert "NK115" not in _kode(
        "Menurut saya, sekolah perlu libur.\n\nMisalnya, siswa lelah.\n\nJadi, libur perlu."
    )


def test_temuan_terurut_menurut_posisi() -> None:
    temuan = periksa("Katanya semua harus libur.\n\nLangit biru.\n\nLaut biru.").temuan
    assert [t.rentang.awal for t in temuan] == sorted(t.rentang.awal for t in temuan)


def test_kutipan_klaim_dipotong_di_batas_kata() -> None:
    teks = "Pendapat itu datang dari orang seperti mereka yang jarang memakai internet."
    hasil = _ringkas(teks)
    assert hasil.endswith("…")
    assert len(hasil) <= 60
    assert hasil[:-1] == teks[: len(hasil) - 1]
    assert teks[len(hasil) - 1] == " "
    assert _ringkas("Pendek sekali.") == "Pendek sekali"
