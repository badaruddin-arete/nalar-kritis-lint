"""Antarmuka baris perintah ``nalar``.

Kode keluar mengikuti kebiasaan linter: 0 bila tidak ada temuan pada ambang
``--gagal-pada``, 1 bila ada, dan 2 untuk galat penggunaan atau berkas yang tidak sah.
"""

from __future__ import annotations

import io
import sys
from enum import StrEnum
from pathlib import Path
from typing import Annotated

import typer
from pydantic import ValidationError
from rich.console import Console
from rich.table import Table

from nalar_kritis._versi import VERSI
from nalar_kritis.adapter.berkas import GalatBerkas, baca_teks, kumpulkan_berkas
from nalar_kritis.adapter.html import HalamanContoh, bangun_situs, laporan_html
from nalar_kritis.adapter.keluaran import (
    WARNA_KEPARAHAN,
    ke_json,
    ke_markdown,
    ke_sarif,
    tulis_teks,
)
from nalar_kritis.inti.analisis import periksa as periksa_teks
from nalar_kritis.inti.aturan import ATURAN
from nalar_kritis.inti.evaluasi import GalatSegmentasi, TeksEmas, evaluasi
from nalar_kritis.inti.leksikon import (
    LeksikonTerkompilasi,
    kompilasi,
    leksikon_bawaan,
    muat_leksikon,
)
from nalar_kritis.inti.model import Keparahan, Laporan
from nalar_kritis.inti.rujukan import RUJUKAN

aplikasi = typer.Typer(
    name="nalar",
    help="Pemeriksa struktur argumen teks berbahasa Indonesia berdasarkan Model Toulmin.",
    no_args_is_help=True,
    add_completion=False,
    rich_markup_mode="rich",
)
_konsol = Console(highlight=False, soft_wrap=False)
_galat = Console(stderr=True, highlight=False)


class Format(StrEnum):
    """Format keluaran perintah ``periksa``."""

    TEKS = "teks"
    JSON = "json"
    MARKDOWN = "markdown"
    SARIF = "sarif"
    HTML = "html"


class Ambang(StrEnum):
    """Keparahan terendah yang membuat perintah keluar dengan kode 1."""

    GALAT = "galat"
    PERINGATAN = "peringatan"
    SARAN = "saran"
    TIDAK_PERNAH = "tidak-pernah"


def _gagal(pesan: str) -> typer.Exit:
    _galat.print(f"[red]galat:[/red] {pesan}")
    return typer.Exit(code=2)


def _versi(nilai: bool) -> None:
    if nilai:
        _konsol.print(f"nalar-kritis-lint {VERSI}")
        raise typer.Exit


@aplikasi.callback()
def utama(
    versi: Annotated[
        bool,
        typer.Option(
            "--versi", "-V", help="Tampilkan versi lalu keluar.", callback=_versi, is_eager=True
        ),
    ] = False,
) -> None:
    """Pemeriksa struktur argumen teks berbahasa Indonesia berdasarkan Model Toulmin."""


def _muat_leksikon(jalur: Path | None) -> LeksikonTerkompilasi:
    if jalur is None:
        return leksikon_bawaan()
    try:
        return kompilasi(muat_leksikon(baca_teks(jalur)))
    except GalatBerkas as e:
        raise _gagal(str(e)) from e
    except (ValidationError, ValueError) as e:
        raise _gagal(f"leksikon {jalur} tidak sah:\n{e}") from e


def _sajikan(format_: Format, daftar: list[Laporan], *, anotasi: bool) -> str:
    match format_:
        case Format.JSON:
            return ke_json(daftar)
        case Format.MARKDOWN:
            return ke_markdown(daftar)
        case Format.SARIF:
            return ke_sarif(daftar)
        case Format.HTML:
            return laporan_html(daftar[0])
        case Format.TEKS:
            penyangga = io.StringIO()
            konsol = Console(file=penyangga, width=100, color_system=None, highlight=False)
            tulis_teks(daftar, konsol, anotasi=anotasi)
            return "\n".join(baris.rstrip() for baris in penyangga.getvalue().splitlines()) + "\n"


@aplikasi.command()
def periksa(
    masukan: Annotated[
        list[str],
        typer.Argument(
            help="Berkas .md atau .txt, folder, atau '-' untuk membaca stdin.", show_default=False
        ),
    ],
    format_: Annotated[
        Format, typer.Option("--format", "-f", help="Format laporan.")
    ] = Format.TEKS,
    keluaran: Annotated[
        Path | None, typer.Option("--keluaran", "-o", help="Tulis laporan ke berkas, bukan layar.")
    ] = None,
    abaikan: Annotated[
        list[str] | None,
        typer.Option("--abaikan", "-a", help="Kode aturan yang dilewati; boleh diulang."),
    ] = None,
    gagal_pada: Annotated[
        Ambang, typer.Option("--gagal-pada", help="Keparahan terendah yang membuat kode keluar 1.")
    ] = Ambang.GALAT,
    leksikon: Annotated[
        Path | None, typer.Option("--leksikon", help="Berkas TOML pengganti leksikon bawaan.")
    ] = None,
    anotasi: Annotated[
        bool, typer.Option("--anotasi", help="Tampilkan label peran setiap kalimat (format teks).")
    ] = False,
) -> None:
    """Periksa struktur argumen satu atau beberapa teks."""
    kode_abaikan = {k.upper() for k in abaikan or []}
    tidak_dikenal = kode_abaikan - ATURAN.keys()
    if tidak_dikenal:
        raise _gagal(f"kode aturan tidak dikenal: {', '.join(sorted(tidak_dikenal))}")
    leks = _muat_leksikon(leksikon)
    try:
        sumber = kumpulkan_berkas(masukan)
        daftar: list[Laporan] = []
        for nama, jalur in sumber:
            teks = sys.stdin.read() if jalur is None else baca_teks(jalur)
            daftar.append(periksa_teks(teks, sumber=nama, leksikon=leks, abaikan=kode_abaikan))
    except GalatBerkas as e:
        raise _gagal(str(e)) from e
    if format_ is Format.HTML and len(daftar) != 1:
        raise _gagal(
            "format html membutuhkan tepat satu teks; gunakan perintah 'situs' untuk banyak teks"
        )
    if format_ is Format.TEKS and keluaran is None:
        tulis_teks(daftar, _konsol, anotasi=anotasi)
    else:
        isi = _sajikan(format_, daftar, anotasi=anotasi)
        if keluaran is None:
            sys.stdout.write(isi)
        else:
            keluaran.parent.mkdir(parents=True, exist_ok=True)
            keluaran.write_text(isi, encoding="utf-8")
            _galat.print(f"laporan ditulis ke {keluaran}")
    if gagal_pada is not Ambang.TIDAK_PERNAH:
        batas = Keparahan(gagal_pada.value).bobot
        if any(t.keparahan.bobot >= batas for lap in daftar for t in lap.temuan):
            raise typer.Exit(code=1)


@aplikasi.command()
def aturan() -> None:
    """Tampilkan katalog aturan pemeriksaan."""
    tabel = Table(title=f"{len(ATURAN)} aturan nalar-kritis-lint", title_justify="left")
    for kolom in ("Kode", "Nama", "Keparahan", "Kategori", "Judul"):
        tabel.add_column(kolom)
    for a in ATURAN.values():
        warna = WARNA_KEPARAHAN[a.keparahan]
        tabel.add_row(a.kode, a.nama, f"[{warna}]{a.keparahan.value}[/]", a.kategori.value, a.judul)
    _konsol.print(tabel)


@aplikasi.command()
def jelaskan(
    kode: Annotated[str, typer.Argument(help="Kode aturan, misalnya NK105.", show_default=False)],
) -> None:
    """Jelaskan satu aturan beserta dasar ilmiahnya."""
    a = ATURAN.get(kode.upper())
    if a is None:
        raise _gagal(f"kode aturan tidak dikenal: {kode}")
    _konsol.print(
        f"[bold]{a.kode} {a.nama}[/bold]  "
        f"[{WARNA_KEPARAHAN[a.keparahan]}]{a.keparahan.value}[/] · {a.kategori.value}"
    )
    _konsol.print(f"\n[bold]{a.judul}[/bold]\n{a.penjelasan}\n\n[bold]Saran:[/bold] {a.saran}")
    if a.rujukan:
        _konsol.print("\n[bold]Rujukan:[/bold]")
        for r in a.rujukan:
            _konsol.print(f"- {RUJUKAN[r].sitasi} {RUJUKAN[r].tautan}")


@aplikasi.command("evaluasi")
def evaluasi_korpus(
    folder: Annotated[
        Path,
        typer.Argument(help="Folder berisi berkas JSON korpus beranotasi.", show_default=False),
    ],
) -> None:
    """Ukur ketepatan pengenal peran terhadap korpus beranotasi."""
    berkas = sorted(folder.glob("*.json")) if folder.is_dir() else []
    if not berkas:
        raise _gagal(f"tidak ada berkas .json di {folder}")
    try:
        korpus = [TeksEmas.model_validate_json(baca_teks(b)) for b in berkas]
        hasil = evaluasi(korpus)
    except (GalatBerkas, ValidationError, GalatSegmentasi) as e:
        raise _gagal(str(e)) from e
    tabel = Table(
        title=f"{hasil.jumlah_teks} teks, {hasil.jumlah_kalimat} kalimat", title_justify="left"
    )
    for kolom in ("Peran", "Presisi", "Perolehan", "F1", "Jumlah"):
        tabel.add_column(kolom, justify="left" if kolom == "Peran" else "right")
    for s in hasil.per_peran:
        tabel.add_row(
            s.peran.value, f"{s.presisi:.2f}", f"{s.perolehan:.2f}", f"{s.f1:.2f}", str(s.dukungan)
        )
    _konsol.print(tabel)
    _konsol.print(
        f"akurasi {hasil.akurasi:.2f} · makro-F1 {hasil.makro_f1:.2f} (peran dengan anotasi)"
    )


_NAMA_CADANGAN = frozenset({"index", "aturan"})


def _nama_halaman(nama: str, folder: Path) -> str:
    """Nama HTML unik dari jalur relatif: ``kelas-a/andi.md`` menjadi ``kelas-a--andi.html``."""
    jalur = Path(nama)
    di_dalam = jalur != folder and jalur.is_relative_to(folder)
    relatif = jalur.relative_to(folder) if di_dalam else Path(jalur.name)
    dasar = "--".join((*relatif.parent.parts, relatif.stem))
    if dasar in _NAMA_CADANGAN:
        dasar = f"teks-{dasar}"
    return f"{dasar}.html"


@aplikasi.command()
def situs(
    folder: Annotated[
        Path, typer.Argument(help="Folder teks contoh (.md atau .txt).", show_default=False)
    ],
    keluaran: Annotated[Path, typer.Option("--keluaran", "-o", help="Folder tujuan situs.")] = Path(
        "_situs"
    ),
    demo: Annotated[
        bool,
        typer.Option("--demo", help="Tambahkan penjelasan alat untuk situs teks contoh."),
    ] = False,
) -> None:
    """Bangun rekap HTML beranotasi untuk satu folder teks, atau situs contoh dengan --demo."""
    leks = leksikon_bawaan()
    try:
        sumber = kumpulkan_berkas([str(folder)])
        contoh = [
            HalamanContoh(
                berkas=_nama_halaman(nama, folder),
                laporan=periksa_teks(baca_teks(jalur), sumber=nama, leksikon=leks),
            )
            for nama, jalur in sumber
            if jalur is not None
        ]
    except GalatBerkas as e:
        raise _gagal(str(e)) from e
    tertulis = bangun_situs(contoh, keluaran, demo=demo)
    _konsol.print(f"{len(tertulis)} halaman ditulis ke {keluaran}")
