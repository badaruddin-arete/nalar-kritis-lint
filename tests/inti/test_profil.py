from __future__ import annotations

import pytest

from nalar_kritis.inti.analisis import periksa
from nalar_kritis.inti.model import Peran
from nalar_kritis.inti.profil import KETERANGAN_TINGKAT


@pytest.mark.parametrize(
    ("teks", "tingkat"),
    [
        ("Langit biru.", 0),
        ("Menurut saya, sekolah harus libur.", 1),
        ("Menurut saya, sekolah harus libur. Misalnya, siswa lelah.", 2),
        (
            "Menurut saya, sekolah perlu libur. Misalnya, siswa lelah. Ada yang berpendapat libur merugikan.",
            3,
        ),
        (
            "Menurut saya, sekolah perlu libur. Misalnya, siswa lelah. Ada yang berpendapat libur merugikan. Namun, pendapat itu keliru.",
            4,
        ),
        (
            "Menurut saya, sekolah perlu libur. Misalnya, siswa lelah. Ada yang berpendapat libur merugikan. Namun, pendapat itu keliru. "
            "Ada pula yang berpendapat guru keberatan. Meskipun demikian, libur tetap penting.",
            5,
        ),
    ],
)
def test_tingkat_struktur(teks: str, tingkat: int) -> None:
    profil = periksa(teks).profil
    assert profil.tingkat == tingkat
    assert profil.keterangan_tingkat == KETERANGAN_TINGKAT[tingkat]


def test_jumlah_dan_kompleksitas() -> None:
    profil = periksa(
        "Menurut saya, sekolah perlu libur. Misalnya, siswa lelah. Artinya, istirahat penting.\n\nLangit biru."
    ).profil
    assert profil.jumlah[Peran.KLAIM] == 1
    assert profil.jumlah[Peran.DATA] == 1
    assert profil.unsur_hadir == (Peran.KLAIM, Peran.DATA, Peran.JAMINAN)
    assert profil.kompleksitas == 3.0


def test_profil_teks_kosong() -> None:
    profil = periksa("").profil
    assert profil.tingkat == 0
    assert profil.kompleksitas == 0.0
    assert profil.unsur_hadir == ()
