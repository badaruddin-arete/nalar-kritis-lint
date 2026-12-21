from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
from typer.testing import CliRunner

from nalar_kritis import __version__
from nalar_kritis.adapter.cli import aplikasi

if TYPE_CHECKING:
    from pathlib import Path

runner = CliRunner()
KUAT = (
    "Menurut saya, sekolah perlu libur. Misalnya, siswa lelah. Artinya, istirahat penting. "
    "Ada yang berpendapat libur merugikan. Namun, pendapat itu keliru.\n"
)


@pytest.fixture
def esai(tmp_path: Path) -> Path:
    jalur = tmp_path / "esai.md"
    jalur.write_text("Katanya semua sekolah harus libur.\n", encoding="utf-8")
    return jalur


def test_versi() -> None:
    hasil = runner.invoke(aplikasi, ["--versi"])
    assert hasil.exit_code == 0
    assert __version__ in hasil.output


def test_tanpa_argumen_menampilkan_bantuan() -> None:
    hasil = runner.invoke(aplikasi, [])
    assert "periksa" in hasil.output


def test_periksa_teks_dan_kode_keluar(esai: Path) -> None:
    hasil = runner.invoke(aplikasi, ["periksa", str(esai)])
    assert hasil.exit_code == 0
    assert "NK108" in hasil.output
    gagal = runner.invoke(aplikasi, ["periksa", str(esai), "--gagal-pada", "peringatan"])
    assert gagal.exit_code == 1
    abaikan = runner.invoke(
        aplikasi,
        [
            "periksa",
            str(esai),
            "--gagal-pada",
            "saran",
            "-a",
            "nk107",
            "-a",
            "NK108",
            "-a",
            "NK103",
        ],
    )
    assert abaikan.exit_code == 0


def test_periksa_galat_tingkat_galat(tmp_path: Path) -> None:
    jalur = tmp_path / "kosong.md"
    jalur.write_text("Langit biru.\n", encoding="utf-8")
    assert runner.invoke(aplikasi, ["periksa", str(jalur)]).exit_code == 1
    hasil = runner.invoke(aplikasi, ["periksa", str(jalur), "--gagal-pada", "tidak-pernah"])
    assert hasil.exit_code == 0


@pytest.mark.parametrize(
    ("fmt", "penanda"),
    [
        ("json", '"alat"'),
        ("sarif", '"2.1.0"'),
        ("markdown", "# Laporan"),
        ("html", "<!doctype html>"),
    ],
)
def test_format_ke_stdout(esai: Path, fmt: str, penanda: str) -> None:
    hasil = runner.invoke(aplikasi, ["periksa", str(esai), "-f", fmt])
    assert hasil.exit_code == 0
    assert penanda in hasil.output


def test_format_ke_berkas(esai: Path, tmp_path: Path) -> None:
    tujuan = tmp_path / "keluar" / "hasil.sarif"
    hasil = runner.invoke(aplikasi, ["periksa", str(esai), "-f", "sarif", "-o", str(tujuan)])
    assert hasil.exit_code == 0
    assert json.loads(tujuan.read_text("utf-8"))["version"] == "2.1.0"


def test_teks_ke_berkas(esai: Path, tmp_path: Path) -> None:
    tujuan = tmp_path / "hasil.txt"
    runner.invoke(aplikasi, ["periksa", str(esai), "-o", str(tujuan), "--anotasi"])
    isi = tujuan.read_text("utf-8")
    assert "NK108" in isi
    assert "[KLAIM]" in isi
    assert "\x1b[" not in isi


def test_stdin() -> None:
    hasil = runner.invoke(aplikasi, ["periksa", "-", "-f", "json"], input=KUAT)
    assert hasil.exit_code == 0
    data = json.loads(hasil.output)
    assert data["laporan"][0]["sumber"] == "<stdin>"
    assert data["laporan"][0]["profil"]["tingkat"] == 4


@pytest.mark.parametrize(
    ("argumen", "pesan"),
    [
        (["periksa", "tidak-ada.md"], "tidak ditemukan"),
        (["periksa", "-", "-a", "NK999"], "NK999"),
        (["jelaskan", "NK000"], "NK000"),
    ],
)
def test_galat_penggunaan_kode_2(argumen: list[str], pesan: str) -> None:
    hasil = runner.invoke(aplikasi, argumen, input="")
    assert hasil.exit_code == 2
    assert pesan in hasil.output


def test_html_menolak_banyak_teks(esai: Path) -> None:
    hasil = runner.invoke(aplikasi, ["periksa", str(esai), str(esai), "-f", "html"])
    assert hasil.exit_code == 2


def test_leksikon_pengganti(esai: Path, tmp_path: Path) -> None:
    leks = tmp_path / "leks.toml"
    leks.write_text(
        'versi = "x"\n[[penanda]]\nperan = "klaim"\nbobot = 1.0\npola = ["katanya"]\n',
        encoding="utf-8",
    )
    hasil = runner.invoke(aplikasi, ["periksa", str(esai), "--leksikon", str(leks), "-f", "json"])
    data = json.loads(hasil.output)
    assert data["laporan"][0]["paragraf"][0]["kalimat"][0]["peran"] == "klaim"
    rusak = tmp_path / "rusak.toml"
    rusak.write_text('versi = "x"\n', encoding="utf-8")
    hasil_rusak = runner.invoke(aplikasi, ["periksa", str(esai), "--leksikon", str(rusak)])
    assert hasil_rusak.exit_code == 2
    assert "tidak sah" in hasil_rusak.output
    hilang = runner.invoke(aplikasi, ["periksa", str(esai), "--leksikon", str(tmp_path / "x.toml")])
    assert hilang.exit_code == 2


def test_aturan_dan_jelaskan() -> None:
    hasil = runner.invoke(aplikasi, ["aturan"])
    assert hasil.exit_code == 0
    assert "NK115" in hasil.output
    jelas = runner.invoke(aplikasi, ["jelaskan", "nk105"])
    assert jelas.exit_code == 0
    assert "10.1002/tea.20035" in jelas.output
    tanpa_rujukan = runner.invoke(aplikasi, ["jelaskan", "NK110"])
    assert "Rujukan" not in tanpa_rujukan.output


def test_evaluasi(akar: Path, tmp_path: Path) -> None:
    hasil = runner.invoke(aplikasi, ["evaluasi", str(akar / "data" / "korpus" / "uji")])
    assert hasil.exit_code == 0
    assert "makro-F1" in hasil.output
    assert runner.invoke(aplikasi, ["evaluasi", str(tmp_path)]).exit_code == 2
    (tmp_path / "rusak.json").write_text("{}", encoding="utf-8")
    assert runner.invoke(aplikasi, ["evaluasi", str(tmp_path)]).exit_code == 2


def test_situs(folder_contoh: Path, tmp_path: Path) -> None:
    hasil = runner.invoke(aplikasi, ["situs", str(folder_contoh), "-o", str(tmp_path / "s")])
    assert hasil.exit_code == 0
    assert (tmp_path / "s" / "ponsel-di-kelas.html").exists()
    assert runner.invoke(aplikasi, ["situs", str(tmp_path / "kosong")]).exit_code == 2


def test_situs_rekap_folder_bersarang(tmp_path: Path) -> None:
    for kelas in ("kelas-a", "kelas-b"):
        (tmp_path / "tugas" / kelas).mkdir(parents=True)
        (tmp_path / "tugas" / kelas / "andi.md").write_text(
            "Menurut saya, sekolah perlu libur.", encoding="utf-8"
        )
    (tmp_path / "tugas" / "index.md").write_text("Menurut saya, ujian perlu.", encoding="utf-8")
    keluar = tmp_path / "rekap"
    hasil = runner.invoke(aplikasi, ["situs", str(tmp_path / "tugas"), "-o", str(keluar)])
    assert hasil.exit_code == 0
    assert (keluar / "kelas-a--andi.html").exists()
    assert (keluar / "kelas-b--andi.html").exists()
    assert (keluar / "teks-index.html").exists()
    beranda = (keluar / "index.html").read_text("utf-8")
    assert "Rekap pemeriksaan" in beranda
    assert "rekaan" not in beranda


def test_situs_demo(folder_contoh: Path, tmp_path: Path) -> None:
    hasil = runner.invoke(
        aplikasi, ["situs", str(folder_contoh), "--demo", "-o", str(tmp_path / "s")]
    )
    assert hasil.exit_code == 0
    assert "Pengguna dan cara pakai" in (tmp_path / "s" / "index.html").read_text("utf-8")


def test_situs_satu_berkas(folder_contoh: Path, tmp_path: Path) -> None:
    berkas = folder_contoh / "ponsel-di-kelas.md"
    hasil = runner.invoke(aplikasi, ["situs", str(berkas), "-o", str(tmp_path / "s")])
    assert hasil.exit_code == 0
    assert (tmp_path / "s" / "ponsel-di-kelas.html").exists()
