"""Penyaji laporan: teks terminal, JSON, Markdown, dan SARIF 2.1.0."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from rich.markup import escape
from rich.table import Table
from rich.text import Text

from nalar_kritis._versi import VERSI
from nalar_kritis.inti.aturan import ATURAN
from nalar_kritis.inti.model import PERAN_TOULMIN, Keparahan, Laporan, Peran
from nalar_kritis.inti.rujukan import RUJUKAN

if TYPE_CHECKING:
    from collections.abc import Sequence

    from rich.console import Console

URL_REPO = "https://github.com/badaruddin-arete/nalar-kritis-lint"
URL_ATURAN = "https://badaruddin-arete.github.io/nalar-kritis-lint/aturan.html"

WARNA_KEPARAHAN = {Keparahan.GALAT: "red", Keparahan.PERINGATAN: "yellow", Keparahan.SARAN: "cyan"}
WARNA_PERAN = {
    Peran.KLAIM: "bold magenta",
    Peran.DATA: "blue",
    Peran.JAMINAN: "green",
    Peran.DUKUNGAN: "cyan",
    Peran.KUALIFIKASI: "yellow",
    Peran.SANGGAHAN: "red",
    Peran.LAIN: "dim",
}
_LEVEL_SARIF = {Keparahan.GALAT: "error", Keparahan.PERINGATAN: "warning", Keparahan.SARAN: "note"}


def ringkasan_profil(laporan: Laporan) -> str:
    """Satu baris jumlah unsur Toulmin."""
    return " · ".join(f"{p.value} {laporan.profil.jumlah[p]}" for p in PERAN_TOULMIN)


def tulis_teks(daftar: Sequence[Laporan], konsol: Console, *, anotasi: bool = False) -> None:
    """Tulis laporan untuk terminal dengan format baris:kolom seperti linter umum."""
    total = dict.fromkeys(Keparahan, 0)
    for laporan in daftar:
        konsol.print(Text(laporan.sumber, style="bold underline"))
        if anotasi:
            for k in laporan.kalimat:
                label = k.peran.value.upper()
                if k.arah is not None:
                    label += f"/{k.arah.value}"
                if k.peran_tambahan:
                    label += "+" + "+".join(p.value for p in k.peran_tambahan)
                baris = Text("  ")
                baris.append(f"[{label}]", style=WARNA_PERAN[k.peran])
                baris.append(" " + k.teks)
                if k.indeks == laporan.tesis:
                    baris.append("  ← tesis", style="bold")
                konsol.print(baris)
            konsol.print()
        if not laporan.temuan:
            konsol.print("  [green]tidak ada temuan[/green]")
        else:
            tabel = Table.grid(padding=(0, 2), pad_edge=True)
            tabel.add_column(no_wrap=True, style="dim", justify="right")
            tabel.add_column(no_wrap=True)
            tabel.add_column(no_wrap=True, style="bold")
            tabel.add_column(ratio=1, overflow="fold")
            for t in laporan.temuan:
                total[t.keparahan] += 1
                isi = Text(t.pesan)
                isi.append("\n" + t.saran, style="dim")
                tabel.add_row(
                    f"{t.mulai.baris}:{t.mulai.kolom}",
                    Text(t.keparahan.value, style=WARNA_KEPARAHAN[t.keparahan]),
                    t.kode,
                    isi,
                )
            konsol.print(tabel)
        konsol.print(f"  [dim]profil Toulmin:[/dim] {ringkasan_profil(laporan)}")
        konsol.print(
            f"  [dim]tingkat struktur:[/dim] [bold]{laporan.profil.tingkat}/5[/bold] "
            f"[dim]{escape(laporan.profil.keterangan_tingkat)}[/dim]"
        )
        konsol.print()
    konsol.print(
        f"{len(daftar)} teks diperiksa: "
        f"[red]{total[Keparahan.GALAT]} galat[/red], "
        f"[yellow]{total[Keparahan.PERINGATAN]} peringatan[/yellow], "
        f"[cyan]{total[Keparahan.SARAN]} saran[/cyan]"
    )


def ke_json(daftar: Sequence[Laporan]) -> str:
    """Seluruh laporan sebagai satu dokumen JSON."""
    isi = {
        "alat": "nalar-kritis-lint",
        "versi": VERSI,
        "laporan": [
            {**lap.model_dump(mode="json"), "jumlah_temuan": len(lap.temuan)} for lap in daftar
        ],
    }
    return json.dumps(isi, ensure_ascii=False, indent=2) + "\n"


def _sel(teks: str) -> str:
    return teks.replace("|", "\\|").replace("\n", " ")


def ke_markdown(daftar: Sequence[Laporan]) -> str:
    """Laporan Markdown yang dapat ditempel ke catatan guru atau komentar tugas."""
    baris: list[str] = ["# Laporan nalar-kritis-lint", ""]
    for lap in daftar:
        p = lap.profil
        baris += [f"## {_sel(lap.judul or lap.sumber)}", "", f"Berkas: `{lap.sumber}`", ""]
        baris += [
            f"**Tingkat struktur argumen: {p.tingkat}/5.** {p.keterangan_tingkat}",
            "",
            "| " + " | ".join(u.value.capitalize() for u in PERAN_TOULMIN) + " |",
            "| " + " | ".join("---:" for _ in PERAN_TOULMIN) + " |",
            "| " + " | ".join(str(p.jumlah[u]) for u in PERAN_TOULMIN) + " |",
            "",
        ]
        if lap.tesis is not None:
            baris += [f"Pendirian utama: _{_sel(lap.kalimat[lap.tesis].teks)}_", ""]
        if not lap.temuan:
            baris += ["Tidak ada temuan.", ""]
            continue
        baris += [
            "| Lokasi | Keparahan | Aturan | Temuan | Saran |",
            "| --- | --- | --- | --- | --- |",
        ]
        baris += [
            f"| {t.mulai.baris}:{t.mulai.kolom} | {t.keparahan.value} | {t.kode} {t.nama} "
            f"| {_sel(t.pesan)} | {_sel(t.saran)} |"
            for t in lap.temuan
        ]
        baris.append("")
    return "\n".join(baris)


def ke_sarif(daftar: Sequence[Laporan]) -> str:
    """Laporan SARIF 2.1.0 untuk GitHub code scanning dan penampil SARIF lain.

    Kolom dihitung dalam titik kode Unicode, dinyatakan lewat ``columnKind``.
    """
    aturan: list[dict[str, Any]] = []
    for a in ATURAN.values():
        bantuan = a.saran
        if a.rujukan:
            bantuan += " Rujukan: " + "; ".join(RUJUKAN[r].sitasi for r in a.rujukan)
        aturan.append(
            {
                "id": a.kode,
                "name": a.nama,
                "shortDescription": {"text": a.judul},
                "fullDescription": {"text": a.penjelasan},
                "help": {"text": bantuan},
                "helpUri": f"{URL_ATURAN}#{a.kode}",
                "defaultConfiguration": {"level": _LEVEL_SARIF[a.keparahan]},
                "properties": {"tags": [a.kategori.value]},
            }
        )
    indeks = {a.kode: i for i, a in enumerate(ATURAN.values())}
    hasil = [
        {
            "ruleId": t.kode,
            "ruleIndex": indeks[t.kode],
            "level": _LEVEL_SARIF[t.keparahan],
            "message": {"text": f"{t.pesan} {t.saran}"},
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": lap.sumber.replace("\\", "/")},
                        "region": {
                            "startLine": t.mulai.baris,
                            "startColumn": t.mulai.kolom,
                            "endLine": t.selesai.baris,
                            "endColumn": t.selesai.kolom,
                        },
                    }
                }
            ],
        }
        for lap in daftar
        for t in lap.temuan
    ]
    dokumen = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "nalar-kritis-lint",
                        "version": VERSI,
                        "semanticVersion": VERSI,
                        "informationUri": URL_REPO,
                        "language": "id",
                        "rules": aturan,
                    }
                },
                "columnKind": "unicodeCodePoints",
                "results": hasil,
            }
        ],
    }
    return json.dumps(dokumen, ensure_ascii=False, indent=2) + "\n"
