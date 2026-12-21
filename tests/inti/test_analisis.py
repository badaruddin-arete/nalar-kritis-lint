from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
from hypothesis import given
from hypothesis import strategies as st

from nalar_kritis import __version__, periksa
from nalar_kritis.inti.model import Keparahan, Peran, Rentang
from nalar_kritis.inti.segmentasi import PetaBaris

if TYPE_CHECKING:
    from pathlib import Path


def test_contoh_kuat(folder_contoh: Path) -> None:
    laporan = periksa((folder_contoh / "ponsel-di-kelas.md").read_text("utf-8"))
    assert laporan.judul == "Ponsel di Ruang Kelas Perlu Diatur, Bukan Dilarang"
    assert laporan.profil.tingkat == 5
    assert laporan.tesis is not None
    assert laporan.kalimat[laporan.tesis].teks.startswith("Menurut saya")
    assert laporan.jumlah_temuan(Keparahan.GALAT) == 0
    assert laporan.jumlah_temuan(Keparahan.PERINGATAN) == 0


def test_contoh_lemah(folder_contoh: Path) -> None:
    laporan = periksa((folder_contoh / "pekerjaan-rumah.md").read_text("utf-8"))
    kode = {t.kode for t in laporan.temuan}
    assert {"NK105", "NK107", "NK108", "NK109", "NK110", "NK111", "NK115"} <= kode
    assert laporan.profil.tingkat == 2


def test_contoh_sedang(folder_contoh: Path) -> None:
    laporan = periksa((folder_contoh / "literasi-digital.md").read_text("utf-8"))
    kode = {t.kode for t in laporan.temuan}
    assert {"NK106", "NK112", "NK113", "NK114"} <= kode
    assert laporan.profil.tingkat == 3


def test_kalimat_topik_dibaca_sebagai_klaim() -> None:
    laporan = periksa("Ponsel mengganggu pelajaran. Misalnya, siswa membuka media sosial.")
    pertama = laporan.kalimat[0]
    assert pertama.peran is Peran.KLAIM
    assert pertama.alasan.startswith("kalimat topik")


def test_tesis_diambil_dari_penutup_bila_pembuka_tanpa_klaim() -> None:
    laporan = periksa("Ada cerita.\n\nMisalnya, siswa lelah.\n\nJadi, sekolah harus libur.")
    assert laporan.tesis == 2


def test_abaikan_aturan() -> None:
    assert periksa("Langit biru.", abaikan={"NK101"}).temuan == ()


def test_abaikan_kode_tidak_dikenal_ditolak() -> None:
    with pytest.raises(ValueError, match="NK999"):
        periksa("x", abaikan={"NK999"})


def test_laporan_membawa_versi_dan_sumber() -> None:
    laporan = periksa("Menurut saya, A.", sumber="esai.md")
    assert laporan.versi == __version__
    assert laporan.sumber == "esai.md"


def test_laporan_json_stabil() -> None:
    teks = "Menurut saya, A. Misalnya, B."
    assert periksa(teks).model_dump_json() == periksa(teks).model_dump_json()


def test_rentang_tidak_boleh_terbalik() -> None:
    with pytest.raises(ValueError, match="tidak boleh lebih kecil"):
        Rentang(awal=5, akhir=2)


_KATA = st.sampled_from(
    [
        "Menurut saya,",
        "sekolah",
        "harus",
        "karena",
        "Namun,",
        "Ada yang berpendapat",
        "semua",
        "katanya",
        "Misalnya,",
        "Artinya,",
        "data",
        "2025",
        "58 persen",
        ".",
        "!",
        "\n\n",
        "# J\n",
        "-",
    ]
)


@given(st.lists(_KATA, max_size=80).map(" ".join))
def test_properti_temuan_selalu_menunjuk_lokasi_sah(teks: str) -> None:
    laporan = periksa(teks)
    peta = PetaBaris(teks)
    for t in laporan.temuan:
        assert 0 <= t.rentang.awal <= t.rentang.akhir <= len(teks)
        assert t.mulai == peta.posisi(t.rentang.awal)
        assert t.selesai == peta.posisi(t.rentang.akhir)
        if t.kalimat is not None:
            k = laporan.kalimat[t.kalimat]
            assert k.rentang.awal <= t.rentang.awal
            assert t.rentang.akhir <= k.rentang.akhir
    assert 0 <= laporan.profil.tingkat <= 5
    if laporan.tesis is not None:
        assert laporan.kalimat[laporan.tesis].memuat(Peran.KLAIM)
