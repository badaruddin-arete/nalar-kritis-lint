from __future__ import annotations

import pytest
from pydantic import ValidationError

from nalar_kritis.inti.leksikon import KODE_SESAT_PIKIR, kompilasi, leksikon_bawaan, muat_leksikon
from nalar_kritis.inti.model import Peran

MINIMAL = """
versi = "uji"
[[penanda]]
peran = "klaim"
bobot = 1.0
pola = ["menurut saya"]
"""


def test_leksikon_bawaan_sah_dan_lengkap() -> None:
    leks = leksikon_bawaan()
    peran = {p.peran for p in leks.penanda}
    assert peran == {
        Peran.KLAIM,
        Peran.DATA,
        Peran.JAMINAN,
        Peran.DUKUNGAN,
        Peran.KUALIFIKASI,
        Peran.SANGGAHAN,
    }
    assert set(leks.sesat_pikir) == KODE_SESAT_PIKIR
    assert leks.mutlak
    assert leks.sumber_kabur
    assert leks.kata_henti
    assert leksikon_bawaan() is leks


def test_leksikon_minimal_dimuat() -> None:
    leks = kompilasi(muat_leksikon(MINIMAL))
    assert [p.frasa for p in leks.penanda] == ["menurut saya"]
    assert leks.sesat_pikir == {}


@pytest.mark.parametrize(
    ("tambahan", "pesan"),
    [
        (
            '[[penanda]]\nperan = "data"\nbobot = 1.0\npola = ["re:(tak tertutup"]\n',
            "pola tidak sah",
        ),
        ('[[penanda]]\nperan = "data"\nbobot = 9.0\npola = ["x"]\n', "less than or equal"),
        ('[[penanda]]\nperan = "data"\nbobot = 1.0\narah = "kontra"\npola = ["x"]\n', "arah wajib"),
        ('[[penanda]]\nperan = "sanggahan"\nbobot = 1.0\npola = ["x"]\n', "arah wajib"),
        ('[[penanda]]\nperan = "lain"\nbobot = 1.0\npola = ["x"]\n', "tidak memakai penanda"),
        ('[[penanda]]\nperan = "data"\nbobot = 1.0\npola = []\n', "at least 1"),
        ('[[sesat_pikir]]\nkode = "NK101"\npola = ["x"]\n', "bukan aturan sesat pikir"),
        ('[[penanda]]\nperan = "data"\nbobot = 1.0\npola = ["x"]\nliar = 1\n', "Extra inputs"),
    ],
)
def test_leksikon_tidak_sah_ditolak(tambahan: str, pesan: str) -> None:
    with pytest.raises(ValidationError, match=pesan):
        muat_leksikon(MINIMAL + tambahan)


def test_leksikon_tanpa_klaim_ditolak() -> None:
    teks = 'versi = "x"\n[[penanda]]\nperan = "data"\nbobot = 1.0\npola = ["data"]\n'
    with pytest.raises(ValidationError, match="paling sedikit satu kelompok penanda klaim"):
        muat_leksikon(teks)


def test_mutlak_tidak_sah_ditolak() -> None:
    with pytest.raises(ValidationError, match="pola tidak sah"):
        muat_leksikon('versi = "x"\nmutlak = ["re:["]\n' + MINIMAL.split("\n", 2)[2])


def test_frasa_cocok_pada_batas_kata_tanpa_membedakan_huruf() -> None:
    leks = kompilasi(muat_leksikon(MINIMAL))
    regex = leks.penanda[0].regex
    assert regex.search("MENURUT   SAYA ini benar")
    assert not regex.search("menurut sayap")
