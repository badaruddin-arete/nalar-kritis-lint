"""Membaca berkas teks dari disk dengan pesan galat yang jelas."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

EKSTENSI = (".md", ".markdown", ".txt")
BATAS_UKURAN = 2_000_000
"""Ukuran berkas maksimal (bita). Esai siswa jauh di bawah batas ini."""


class GalatBerkas(Exception):
    """Berkas tidak ada, tidak dapat dibaca, terlalu besar, atau bukan UTF-8."""


def baca_teks(jalur: Path) -> str:
    """Baca berkas UTF-8 (BOM dibuang, akhir baris CRLF dinormalkan)."""
    if jalur.is_dir():
        # Windows menolak membuka folder dengan PermissionError, bukan IsADirectoryError.
        msg = f"{jalur}: berupa folder, bukan berkas"
        raise GalatBerkas(msg)
    try:
        if jalur.stat().st_size > BATAS_UKURAN:
            msg = f"{jalur}: berkas lebih besar dari {BATAS_UKURAN:,} bita".replace(",", ".")
            raise GalatBerkas(msg)
        data = jalur.read_bytes()
    except FileNotFoundError as e:
        msg = f"{jalur}: berkas tidak ditemukan"
        raise GalatBerkas(msg) from e
    except PermissionError as e:
        msg = f"{jalur}: tidak ada izin membaca"
        raise GalatBerkas(msg) from e
    try:
        teks = data.decode("utf-8-sig")
    except UnicodeDecodeError as e:
        msg = f"{jalur}: bukan teks UTF-8 (posisi bita {e.start})"
        raise GalatBerkas(msg) from e
    return teks.replace("\r\n", "\n").replace("\r", "\n")


def kumpulkan_berkas(masukan: Sequence[str]) -> list[tuple[str, Path | None]]:
    """Ubah argumen menjadi daftar (nama tampilan, jalur). ``-`` berarti stdin (jalur None).

    Folder ditelusuri secara rekursif untuk berkas .md, .markdown, dan .txt, diurutkan
    menurut jalur agar hasilnya stabil di semua sistem operasi.
    """
    hasil: list[tuple[str, Path | None]] = []
    for item in masukan:
        if item == "-":
            hasil.append(("<stdin>", None))
            continue
        jalur = Path(item)
        if jalur.is_dir():
            temuan = sorted(
                (p for p in jalur.rglob("*") if p.is_file() and p.suffix.lower() in EKSTENSI),
                key=lambda p: p.as_posix(),
            )
            if not temuan:
                msg = f"{jalur}: tidak ada berkas {', '.join(EKSTENSI)} di folder ini"
                raise GalatBerkas(msg)
            hasil.extend((p.as_posix(), p) for p in temuan)
        elif jalur.exists():
            hasil.append((jalur.as_posix(), jalur))
        else:
            msg = f"{jalur}: berkas tidak ditemukan"
            raise GalatBerkas(msg)
    return hasil
