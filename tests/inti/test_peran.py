from __future__ import annotations

import pytest
from hypothesis import given
from hypothesis import strategies as st

from nalar_kritis.inti.leksikon import leksikon_bawaan
from nalar_kritis.inti.model import ArahSanggahan, Penanda, Peran, Rentang
from nalar_kritis.inti.peran import cari_penanda, tentukan_peran


def _peran(kalimat: str) -> tuple[Peran, tuple[Peran, ...], ArahSanggahan | None]:
    hasil = tentukan_peran(
        cari_penanda(kalimat, Rentang(awal=0, akhir=len(kalimat)), leksikon_bawaan())
    )
    return hasil.peran, hasil.peran_tambahan, hasil.arah


@pytest.mark.parametrize(
    ("kalimat", "peran"),
    [
        ("Menurut saya, sekolah sebaiknya mengatur ponsel.", Peran.KLAIM),
        ("Oleh karena itu, aturan ini layak diuji.", Peran.KLAIM),
        ("Survei pada 2025 mencatat 58 persen siswa terganggu.", Peran.DATA),
        ("Misalnya, guru memakai kamus daring.", Peran.DATA),
        ("Hal ini berarti masalahnya ada pada cara pemakaian.", Peran.JAMINAN),
        ("Jika guru menentukan waktunya, maka ponsel menjadi alat belajar.", Peran.JAMINAN),
        ("Sesuai dengan Pasal 12 tata tertib, ponsel boleh dipakai.", Peran.DUKUNGAN),
        ("Gagasan ini dikemukakan oleh Toulmin (2003).", Peran.DUKUNGAN),
        ("Sebagian orang berpendapat bahwa larangan lebih mudah.", Peran.SANGGAHAN),
        ("Meskipun demikian, beban itu dapat dikurangi.", Peran.SANGGAHAN),
        ("Langit berwarna biru.", Peran.LAIN),
    ],
)
def test_peran_utama(kalimat: str, peran: Peran) -> None:
    assert _peran(kalimat)[0] is peran


def test_pernyataan_berpagar_tanpa_penanda_lain_dibaca_klaim() -> None:
    peran, tambahan, _ = _peran("Ponsel kemungkinan besar mengganggu konsentrasi.")
    assert peran is Peran.KLAIM
    assert tambahan == (Peran.KUALIFIKASI,)


def test_karena_di_tengah_menjadi_data_tambahan() -> None:
    peran, tambahan, _ = _peran("Sekolah harus membatasi ponsel karena ponsel mengganggu.")
    assert peran is Peran.KLAIM
    assert Peran.DATA in tambahan


def test_karena_di_awal_menjadi_data_utama() -> None:
    assert _peran("Karena ponsel mengganggu, sekolah membatasinya.")[0] is Peran.DATA


def test_penanda_awal_saja_diabaikan_di_tengah() -> None:
    assert _peran("Ia bilang jadi ketua kelas.")[0] is Peran.LAIN


def test_arah_sanggahan() -> None:
    assert _peran("Ada yang berpendapat seragam membatasi ekspresi.")[2] is ArahSanggahan.KONTRA
    assert _peran("Namun, ekspresi diri tetap dapat disalurkan.")[2] is ArahSanggahan.BANTAHAN
    assert _peran("Langit biru.")[2] is None


def test_frasa_terpanjang_menang_saat_bertumpang_tindih() -> None:
    kalimat = "Kebijakan ini kemungkinan besar berhasil."
    temuan = cari_penanda(kalimat, Rentang(awal=0, akhir=len(kalimat)), leksikon_bawaan())
    assert [p.frasa for p in temuan] == ["kemungkinan besar"]


def test_rentang_penanda_menunjuk_teks_asli_dengan_geseran() -> None:
    teks = "Awal. Oleh karena itu, kita setuju."
    rentang = Rentang(awal=6, akhir=len(teks))
    temuan = cari_penanda(teks, rentang, leksikon_bawaan())
    assert teks[temuan[0].rentang.awal : temuan[0].rentang.akhir] == "Oleh karena itu"


def test_tanpa_penanda() -> None:
    hasil = tentukan_peran(())
    assert hasil.peran is Peran.LAIN
    assert hasil.keyakinan == 0.0


def test_seri_skor_diputus_dengan_prioritas() -> None:
    penanda = (
        Penanda(
            peran=Peran.SANGGAHAN,
            frasa="namun",
            rentang=Rentang(awal=0, akhir=5),
            bobot=1.0,
            arah=ArahSanggahan.BANTAHAN,
        ),
        Penanda(peran=Peran.KLAIM, frasa="harus", rentang=Rentang(awal=7, akhir=12), bobot=1.0),
    )
    hasil = tentukan_peran(penanda)
    assert hasil.peran is Peran.KLAIM
    assert hasil.peran_tambahan == (Peran.SANGGAHAN,)
    assert hasil.arah is ArahSanggahan.BANTAHAN
    assert "'namun' (sanggahan)" in hasil.alasan


@given(st.text(max_size=300))
def test_properti_peran_selalu_sah(kalimat: str) -> None:
    temuan = cari_penanda(kalimat, Rentang(awal=0, akhir=len(kalimat)), leksikon_bawaan())
    for p in temuan:
        assert 0 <= p.rentang.awal < p.rentang.akhir <= len(kalimat)
    hasil = tentukan_peran(temuan)
    assert 0.0 <= hasil.keyakinan <= 1.0
    assert hasil.peran not in hasil.peran_tambahan
    assert (hasil.arah is not None) == (Peran.SANGGAHAN in (hasil.peran, *hasil.peran_tambahan))
