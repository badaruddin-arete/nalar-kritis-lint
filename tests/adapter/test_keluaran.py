from __future__ import annotations

import json

from rich.console import Console

from nalar_kritis import periksa
from nalar_kritis.adapter.keluaran import ke_json, ke_markdown, ke_sarif, tulis_teks
from nalar_kritis.inti.aturan import ATURAN
from nalar_kritis.inti.model import Laporan

TEKS_LEMAH = "Katanya semua sekolah harus libur.\n\nLangit biru. Laut biru.\n\nAwan putih."


def _laporan(teks: str = TEKS_LEMAH, sumber: str = "tugas\\esai.md") -> Laporan:
    return periksa(teks, sumber=sumber)


def test_json_dapat_diurai_dan_lengkap() -> None:
    data = json.loads(ke_json([_laporan(), _laporan("Menurut saya, sekolah perlu libur.")]))
    assert data["alat"] == "nalar-kritis-lint"
    assert len(data["laporan"]) == 2
    pertama = data["laporan"][0]
    assert pertama["jumlah_temuan"] == len(pertama["temuan"])
    assert Laporan.model_validate({k: v for k, v in pertama.items() if k != "jumlah_temuan"})


def test_markdown_memuat_tabel_dan_escape() -> None:
    md = ke_markdown([_laporan("Menurut saya | sekolah harus libur.")])
    assert "Pendirian utama: _Menurut saya \\| sekolah harus libur._" in md
    md2 = ke_markdown(
        [
            _laporan(),
            periksa(
                "Menurut saya, sekolah harus libur. Misalnya, siswa lelah. Artinya, istirahat penting. Namun, ada yang berpendapat libur merugikan. Namun, pendapat itu keliru."
            ),
        ]
    )
    assert "**Tingkat struktur argumen:" in md2
    assert "Tidak ada temuan." in md2
    assert "| Klaim | Data |" in md2


def test_sarif_valid_secara_struktur() -> None:
    lap = _laporan()
    sarif = json.loads(ke_sarif([lap]))
    assert sarif["version"] == "2.1.0"
    run = sarif["runs"][0]
    assert run["columnKind"] == "unicodeCodePoints"
    aturan = run["tool"]["driver"]["rules"]
    assert [a["id"] for a in aturan] == list(ATURAN)
    assert all(a["helpUri"].endswith("#" + a["id"]) for a in aturan)
    assert len(run["results"]) == len(lap.temuan)
    for hasil, temuan in zip(run["results"], lap.temuan, strict=True):
        assert aturan[hasil["ruleIndex"]]["id"] == hasil["ruleId"] == temuan.kode
        assert hasil["level"] in {"error", "warning", "note"}
        lokasi = hasil["locations"][0]["physicalLocation"]
        assert lokasi["artifactLocation"]["uri"] == "tugas/esai.md"
        assert lokasi["region"]["startLine"] == temuan.mulai.baris
    tingkat = {r["ruleId"]: r["level"] for r in run["results"]}
    assert tingkat["NK108"] == "warning"


def test_sarif_rujukan_masuk_bantuan() -> None:
    aturan = json.loads(ke_sarif([]))["runs"][0]["tool"]["driver"]["rules"]
    nk105 = next(a for a in aturan if a["id"] == "NK105")
    assert "Rujukan: Osborne" in nk105["help"]["text"]
    nk110 = next(a for a in aturan if a["id"] == "NK110")
    assert "Rujukan" not in nk110["help"]["text"]


def test_teks_terminal() -> None:
    konsol = Console(record=True, width=120, force_terminal=False)
    tulis_teks(
        [_laporan(), _laporan("Menurut saya, sekolah perlu libur karena siswa lelah.")],
        konsol,
        anotasi=True,
    )
    keluar = konsol.export_text()
    assert "[KLAIM]" in keluar
    assert "NK108" in keluar
    assert "← tesis" in keluar
    assert "2 teks diperiksa" in keluar


def test_teks_terminal_kalimat_sanggahan_berlabel_arah() -> None:
    konsol = Console(record=True, width=120, force_terminal=False)
    tulis_teks([_laporan("Ada yang berpendapat libur merugikan.")], konsol, anotasi=True)
    assert "[SANGGAHAN/kontra]" in konsol.export_text()
