"""Pengenalan peran Toulmin pada tingkat kalimat dengan penanda wacana berbobot.

Pendekatan ini sengaja sederhana dan dapat dijelaskan. Setiap keputusan menyimpan
penanda yang memicunya, sehingga siswa dan guru dapat melihat alasan di balik label.
Stab dan Gurevych (2017) memakai penanda wacana dan posisi kalimat di antara ciri untuk
mengenali komponen argumen pada esai persuasif; pengurai ini memakai kedua ciri itu
tanpa model statistik.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nalar_kritis.inti.model import ArahSanggahan, Penanda, Peran, Rentang

if TYPE_CHECKING:
    from nalar_kritis.inti.leksikon import LeksikonTerkompilasi

AMBANG_TAMBAHAN = 0.8
"""Skor minimal agar sebuah peran dicatat sebagai peran tambahan."""

_PRIORITAS: tuple[Peran, ...] = (
    Peran.KLAIM,
    Peran.DATA,
    Peran.DUKUNGAN,
    Peran.JAMINAN,
    Peran.SANGGAHAN,
)
_PEMBUKA = re.compile(r"[\s\"'“‘(\[]*")


@dataclass(frozen=True, slots=True)
class HasilPeran:
    """Keputusan peran untuk satu kalimat."""

    peran: Peran
    peran_tambahan: tuple[Peran, ...]
    arah: ArahSanggahan | None
    keyakinan: float
    penanda: tuple[Penanda, ...]
    alasan: str


def _angka(nilai: float) -> str:
    return f"{nilai:.1f}".replace(".", ",")


def cari_penanda(
    tersamar: str, rentang: Rentang, leksikon: LeksikonTerkompilasi
) -> tuple[Penanda, ...]:
    """Cari penanda di dalam satu kalimat; rentang hasil menunjuk teks asli.

    Frasa harfiah yang bertumpang tindih diselesaikan dengan mendahulukan frasa
    terpanjang, sehingga "kemungkinan besar" tidak dihitung dua kali sebagai
    "kemungkinan". Pola ekspresi reguler adalah ciri tambahan dan tidak saling
    menutupi.
    """
    awal_isi = _PEMBUKA.match(tersamar, rentang.awal, rentang.akhir)
    titik_awal = awal_isi.end() if awal_isi else rentang.awal
    harfiah: list[Penanda] = []
    regex: list[Penanda] = []
    for pola in leksikon.penanda:
        for m in pola.regex.finditer(tersamar, rentang.awal, rentang.akhir):
            if m.end() == m.start():
                continue
            if pola.awal_saja and m.start() != titik_awal:
                continue
            temu = Penanda(
                peran=pola.peran,
                frasa=" ".join(m.group().split()),
                rentang=Rentang(awal=m.start(), akhir=m.end()),
                bobot=pola.bobot,
                arah=pola.arah,
            )
            (regex if pola.frasa.startswith("re:") else harfiah).append(temu)
    terpilih: list[Penanda] = []
    terpakai: list[Rentang] = []
    for temu in sorted(harfiah, key=lambda t: (-t.rentang.panjang, -t.bobot, t.rentang.awal)):
        r = temu.rentang
        sama = [p for p in terpilih if p.rentang == r]
        if sama:
            if all(p.peran is not temu.peran for p in sama):
                terpilih.append(temu)
            continue
        if any(r.awal < u.akhir and u.awal < r.akhir for u in terpakai):
            continue
        terpilih.append(temu)
        terpakai.append(r)
    unik_regex: dict[tuple[Peran, int, int], Penanda] = {}
    for temu in regex:
        kunci = (temu.peran, temu.rentang.awal, temu.rentang.akhir)
        if kunci not in unik_regex or unik_regex[kunci].bobot < temu.bobot:
            unik_regex[kunci] = temu
    return tuple(
        sorted([*terpilih, *unik_regex.values()], key=lambda t: (t.rentang.awal, t.peran.value))
    )


def tentukan_peran(penanda: tuple[Penanda, ...]) -> HasilPeran:
    """Tentukan peran utama, peran tambahan, arah sanggahan, dan tingkat keyakinan."""
    skor: dict[Peran, float] = {}
    for p in penanda:
        skor[p.peran] = skor.get(p.peran, 0.0) + p.bobot
    if not skor:
        return HasilPeran(Peran.LAIN, (), None, 0.0, penanda, "tidak ada penanda wacana")
    total = sum(skor.values())
    utama_calon = {k: v for k, v in skor.items() if k is not Peran.KUALIFIKASI}
    if not utama_calon:
        utama = Peran.KLAIM
        keyakinan = 0.4
        alasan_awal = "pernyataan berpagar tanpa penanda lain dibaca sebagai klaim"
    else:
        utama = max(utama_calon, key=lambda k: (utama_calon[k], -_PRIORITAS.index(k)))
        keyakinan = round(utama_calon[utama] / total, 2)
        alasan_awal = f"skor {utama.value} {_angka(utama_calon[utama])} dari total {_angka(total)}"
    tambahan = tuple(
        p
        for p in (*_PRIORITAS, Peran.KUALIFIKASI)
        if p is not utama and skor.get(p, 0.0) >= AMBANG_TAMBAHAN
    )
    arah: ArahSanggahan | None = None
    if Peran.SANGGAHAN in (utama, *tambahan):
        kontra = sum(p.bobot for p in penanda if p.arah is ArahSanggahan.KONTRA)
        bantahan = sum(p.bobot for p in penanda if p.arah is ArahSanggahan.BANTAHAN)
        arah = ArahSanggahan.KONTRA if kontra > bantahan else ArahSanggahan.BANTAHAN
    frasa = ", ".join(f"'{p.frasa}' ({p.peran.value})" for p in penanda)
    return HasilPeran(utama, tambahan, arah, keyakinan, penanda, f"{alasan_awal}; penanda: {frasa}")
