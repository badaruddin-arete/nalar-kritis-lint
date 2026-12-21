from __future__ import annotations

from pathlib import Path

import pytest

from nalar_kritis.adapter import berkas
from nalar_kritis.adapter.berkas import GalatBerkas, baca_teks, kumpulkan_berkas


def test_bom_dan_crlf_dinormalkan(tmp_path: Path) -> None:
    jalur = tmp_path / "a.md"
    jalur.write_bytes("\ufeffBaris satu.\r\nBaris dua.\rTiga.".encode())
    assert baca_teks(jalur) == "Baris satu.\nBaris dua.\nTiga."


def test_bukan_utf8(tmp_path: Path) -> None:
    jalur = tmp_path / "a.txt"
    jalur.write_bytes(b"caf\xe9")
    with pytest.raises(GalatBerkas, match="bukan teks UTF-8"):
        baca_teks(jalur)


def test_berkas_hilang_dan_folder(tmp_path: Path) -> None:
    with pytest.raises(GalatBerkas, match="tidak ditemukan"):
        baca_teks(tmp_path / "x.md")
    with pytest.raises(GalatBerkas, match="berupa folder"):
        baca_teks(tmp_path)


def test_berkas_terlalu_besar(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    jalur = tmp_path / "besar.md"
    jalur.write_text("x" * 20, encoding="utf-8")
    monkeypatch.setattr(berkas, "BATAS_UKURAN", 10)
    with pytest.raises(GalatBerkas, match="lebih besar"):
        baca_teks(jalur)


def test_tanpa_izin(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    jalur = tmp_path / "a.md"
    jalur.write_text("x", encoding="utf-8")

    def tolak(_: Path) -> bytes:
        raise PermissionError

    monkeypatch.setattr(Path, "read_bytes", tolak)
    with pytest.raises(GalatBerkas, match="izin"):
        baca_teks(jalur)


def test_kumpulkan_folder_rekursif_terurut(tmp_path: Path) -> None:
    (tmp_path / "b").mkdir()
    for nama in ("b/z.md", "a.TXT", "c.markdown", "abaikan.pdf"):
        (tmp_path / nama).write_text("x", encoding="utf-8")
    hasil = kumpulkan_berkas([str(tmp_path), "-"])
    berkas = [Path(n).name for n, _ in hasil[:-1]]
    assert berkas == ["a.TXT", "z.md", "c.markdown"]
    assert hasil[-1] == ("<stdin>", None)


def test_kumpulkan_galat(tmp_path: Path) -> None:
    with pytest.raises(GalatBerkas, match="tidak ada berkas"):
        kumpulkan_berkas([str(tmp_path)])
    with pytest.raises(GalatBerkas, match="tidak ditemukan"):
        kumpulkan_berkas([str(tmp_path / "x.md")])
