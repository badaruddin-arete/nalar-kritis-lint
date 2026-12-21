from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from nalar_kritis.inti.evaluasi import GalatSegmentasi, KalimatEmas, TeksEmas, evaluasi
from nalar_kritis.inti.model import Peran

if TYPE_CHECKING:
    from pathlib import Path


def _korpus(akar: Path, bagian: str) -> list[TeksEmas]:
    berkas = sorted((akar / "data" / "korpus" / bagian).glob("*.json"))
    assert berkas
    return [TeksEmas.model_validate_json(b.read_text("utf-8")) for b in berkas]


@pytest.mark.parametrize("bagian", ["pengembangan", "uji"])
def test_korpus_sah_dan_tersegmentasi_sama(akar: Path, bagian: str) -> None:
    hasil = evaluasi(_korpus(akar, bagian))
    assert hasil.jumlah_kalimat == sum(sum(b.values()) for b in hasil.matriks.values())


def test_angka_evaluasi_tidak_turun(akar: Path) -> None:
    """Penjaga regresi: angka yang dilaporkan di docs/METODOLOGI.md."""
    pengembangan = evaluasi(_korpus(akar, "pengembangan"))
    uji = evaluasi(_korpus(akar, "uji"))
    assert pengembangan.akurasi >= 0.84
    assert uji.akurasi >= 0.84
    assert uji.makro_f1 >= 0.88


def test_segmentasi_tidak_cocok_ditolak() -> None:
    teks = TeksEmas(
        id="rusak",
        judul="Rusak",
        paragraf=((KalimatEmas(teks="Satu. Dua.", peran=Peran.LAIN),),),
    )
    with pytest.raises(GalatSegmentasi, match="rusak"):
        evaluasi([teks])


def test_korpus_kosong() -> None:
    hasil = evaluasi([])
    assert hasil.akurasi == 0.0
    assert hasil.makro_f1 == 0.0


def test_skor_sempurna_pada_teks_mudah() -> None:
    teks = TeksEmas(
        id="mudah",
        judul="Mudah",
        paragraf=(
            (
                KalimatEmas(teks="Menurut saya, sekolah harus libur.", peran=Peran.KLAIM),
                KalimatEmas(teks="Misalnya, siswa lelah.", peran=Peran.DATA),
            ),
        ),
    )
    hasil = evaluasi([teks])
    assert hasil.akurasi == 1.0
    skor = {s.peran: s for s in hasil.per_peran}
    assert skor[Peran.KLAIM].f1 == 1.0
    assert skor[Peran.JAMINAN].dukungan == 0
