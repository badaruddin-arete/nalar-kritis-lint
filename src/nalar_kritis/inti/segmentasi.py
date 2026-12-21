"""Segmentasi teks bahasa Indonesia menjadi paragraf dan kalimat dengan offset asli.

Markdown tidak diurai menjadi pohon. Penanda format (judul, daftar, penekanan, tautan,
blok kode, komentar HTML) diganti spasi dengan panjang yang sama, sehingga setiap
rentang kalimat tetap menunjuk posisi yang benar di berkas asli. Prinsip ini membuat
lokasi temuan dapat dipakai langsung oleh editor teks dan pemindai SARIF.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from nalar_kritis.inti.model import Posisi, Rentang

_SINGKATAN_GELAR = frozenset(
    {
        "bpk",
        "bu",
        "dr",
        "drs",
        "dra",
        "h",
        "hj",
        "ir",
        "jl",
        "kab",
        "kec",
        "kel",
        "no",
        "nomor",
        "hlm",
        "hal",
        "prof",
        "pt",
        "sdr",
        "sdri",
        "st",
        "tn",
        "ny",
        "yth",
        "vol",
        "tgl",
        "kol",
        "let",
        "mayjen",
        "brigjen",
        "jend",
        "rt",
        "rw",
        "a.n",
        "u.p",
        "s.pd",
        "m.pd",
        "s.kom",
        "m.kom",
        "s.h",
        "m.h",
        "ph.d",
        "m.si",
        "s.si",
        "s.e",
        "m.m",
        "s.t",
        "m.t",
        "dkk",
        "spt",
        "tsb",
    }
)
"""Singkatan yang hampir tidak pernah mengakhiri kalimat walaupun diikuti huruf kapital."""

_PENUTUP_KALIMAT = re.compile(r"[.!?…]+[\"'”’)\]]*")
_AWAL_BERIKUT = re.compile(r"\s+(?=[\"'“‘(\[]?[A-Z0-9À-Þ])")
_KATA_SEBELUM = re.compile(r"([A-Za-z][A-Za-z.]*)$")
_PARAGRAF = re.compile(r"\n[ \t]*\n+")
_SPASI = re.compile(r"\s+")
_SPASI_SEBELUM_TANDA = re.compile(r"\s+(?=[.,;:!?…)\]])")


@dataclass(frozen=True, slots=True)
class Segmen:
    """Kalimat hasil segmentasi sebelum diberi peran."""

    paragraf: int
    teks: str
    rentang: Rentang


@dataclass(frozen=True, slots=True)
class HasilSegmentasi:
    """Paragraf, kalimat, dan judul dokumen."""

    judul: str | None
    tersamar: str
    paragraf: tuple[Rentang, ...]
    segmen: tuple[Segmen, ...]


def _isi_spasi(teks: list[str], awal: int, akhir: int) -> None:
    for i in range(awal, akhir):
        if teks[i] != "\n":
            teks[i] = " "


def samarkan_markdown(teks: str) -> tuple[str, str | None]:
    """Ganti penanda Markdown dengan spasi tanpa mengubah panjang teks.

    Mengembalikan teks tersamar dan judul tingkat pertama bila ada.
    """
    buf = list(teks)
    judul: str | None = None
    for pola in (
        re.compile(r"^(```|~~~).*?(^\1[^\n]*$|\Z)", re.MULTILINE | re.DOTALL),
        re.compile(r"<!--.*?(-->|\Z)", re.DOTALL),
        re.compile(r"\A---\n.*?\n---[ \t]*$", re.DOTALL | re.MULTILINE),
    ):
        for m in pola.finditer(teks):
            _isi_spasi(buf, m.start(), m.end())
    for m in re.finditer(r"^[ \t]{0,3}(#{1,6})[ \t]+(.*)$", teks, re.MULTILINE):
        if judul is None and len(m.group(1)) == 1 and "".join(buf[m.start() : m.end()]).strip():
            judul = m.group(2).strip().rstrip("#").strip() or None
        _isi_spasi(buf, m.start(), m.end())
    for m in re.finditer(r"^[ \t]*(?:>[ \t]?)+", teks, re.MULTILINE):
        _isi_spasi(buf, m.start(), m.end())
    for m in re.finditer(r"^[ \t]*(?:[-*+]|\d{1,3}[.)])[ \t]+", teks, re.MULTILINE):
        _isi_spasi(buf, m.start(), m.end())
    for m in re.finditer(r"!?\[([^\]\n]*)\]\([^)\n]*\)", teks):
        _isi_spasi(buf, m.start(), m.start(1))
        _isi_spasi(buf, m.end(1), m.end())
    for m in re.finditer(r"(\*\*|__|\*|_|`)(?=\S)([^\n]*?\S)\1", teks):
        penanda = len(m.group(1))
        _isi_spasi(buf, m.start(), m.start() + penanda)
        _isi_spasi(buf, m.end() - penanda, m.end())
    return "".join(buf), judul


def _batas_kalimat(teks: str, awal: int, akhir: int) -> list[tuple[int, int]]:
    """Cari rentang kalimat di dalam satu blok (tanpa baris kosong)."""
    hasil: list[tuple[int, int]] = []
    mulai = awal
    for m in _PENUTUP_KALIMAT.finditer(teks, awal, akhir):
        lanjut = _AWAL_BERIKUT.match(teks, m.end(), akhir)
        if lanjut is None:
            continue
        if m.group().startswith(".") and len(m.group()) == 1:
            kata = _KATA_SEBELUM.search(teks, mulai, m.start())
            if kata is not None:
                token = kata.group(1).lower()
                if token in _SINGKATAN_GELAR or (len(token) == 1 and token.isalpha()):
                    continue
        hasil.append((mulai, m.end()))
        mulai = lanjut.end()
    hasil.append((mulai, akhir))
    return hasil


def _pangkas(teks: str, awal: int, akhir: int) -> tuple[int, int]:
    while awal < akhir and teks[awal].isspace():
        awal += 1
    while akhir > awal and teks[akhir - 1].isspace():
        akhir -= 1
    return awal, akhir


def _blok_baris(asli: str, tersamar: str, awal: int, akhir: int) -> list[tuple[int, int]]:
    """Pecah paragraf pada butir daftar agar setiap butir menjadi satuan sendiri."""
    blok: list[tuple[int, int]] = []
    mulai = awal
    for m in re.finditer(r"\n(?=[ \t]*(?:[-*+]|\d{1,3}[.)])[ \t]+)", asli[awal:akhir]):
        potong = awal + m.start()
        if tersamar[mulai:potong].strip():
            blok.append((mulai, potong))
        mulai = potong + 1
    blok.append((mulai, akhir))
    return blok


def segmentasi(teks: str) -> HasilSegmentasi:
    """Pecah teks menjadi paragraf dan kalimat.

    Rentang yang dikembalikan selalu menunjuk teks asli. Teks kalimat dinormalkan:
    penanda Markdown dibuang dan spasi beruntun disatukan.
    """
    tersamar, judul = samarkan_markdown(teks)
    paragraf: list[Rentang] = []
    segmen: list[Segmen] = []
    batas = list(_PARAGRAF.finditer(tersamar))
    titik_awal = [0, *(m.end() for m in batas)]
    titik_akhir = [*(m.start() for m in batas), len(tersamar)]
    for mentah_awal, mentah_akhir in zip(titik_awal, titik_akhir, strict=True):
        awal_p, akhir_p = _pangkas(tersamar, mentah_awal, mentah_akhir)
        if awal_p >= akhir_p:
            continue
        nomor = len(paragraf)
        kalimat_paragraf: list[Segmen] = []
        for awal_b, akhir_b in _blok_baris(teks, tersamar, awal_p, akhir_p):
            for batas_awal, batas_akhir in _batas_kalimat(tersamar, awal_b, akhir_b):
                awal_k, akhir_k = _pangkas(tersamar, batas_awal, batas_akhir)
                isi = normalkan(tersamar[awal_k:akhir_k])
                if any(c.isalnum() for c in isi):
                    kalimat_paragraf.append(Segmen(nomor, isi, Rentang(awal=awal_k, akhir=akhir_k)))
        if kalimat_paragraf:
            paragraf.append(Rentang(awal=awal_p, akhir=akhir_p))
            segmen.extend(kalimat_paragraf)
    return HasilSegmentasi(
        judul=judul, tersamar=tersamar, paragraf=tuple(paragraf), segmen=tuple(segmen)
    )


def normalkan(potongan: str) -> str:
    """Satukan spasi beruntun dan hapus spasi sisa penyamaran sebelum tanda baca."""
    return _SPASI_SEBELUM_TANDA.sub("", _SPASI.sub(" ", potongan)).strip()


class PetaBaris:
    """Mengubah offset titik kode menjadi posisi baris dan kolom (mulai 1)."""

    def __init__(self, teks: str) -> None:
        self._awal_baris = [0]
        self._awal_baris.extend(i + 1 for i, c in enumerate(teks) if c == "\n")

    def posisi(self, offset: int) -> Posisi:
        """Posisi untuk satu offset."""
        kiri, kanan = 0, len(self._awal_baris) - 1
        while kiri < kanan:
            tengah = (kiri + kanan + 1) // 2
            if self._awal_baris[tengah] <= offset:
                kiri = tengah
            else:
                kanan = tengah - 1
        return Posisi(baris=kiri + 1, kolom=offset - self._awal_baris[kiri] + 1)
