"""Profil Toulmin dan tingkat struktur argumen.

Chuang dan Yan (2022) menemukan bahwa kehadiran satu unsur Toulmin saja tidak
membedakan tingkat kecakapan menulis; yang membedakan adalah ko-okurensi beberapa
unsur dalam satu argumen. Karena itu profil memuat ukuran kompleksitas, yaitu rerata
banyaknya unsur berbeda pada paragraf yang memuat klaim.

Tingkat 0 sampai 5 diadaptasi dari lima tingkat kualitas argumentasi Osborne, Erduran,
dan Simon (2004), dengan tingkat 0 untuk teks tanpa klaim.
"""

from __future__ import annotations

from nalar_kritis.inti.aturan import pasangan_kontra
from nalar_kritis.inti.model import PERAN_TOULMIN, Paragraf, Peran, ProfilToulmin

KETERANGAN_TINGKAT: dict[int, str] = {
    0: "Belum ada klaim yang dapat dikenali.",
    1: "Klaim berdiri tanpa data, jaminan, atau dukungan.",
    2: "Klaim didukung data, jaminan, atau dukungan, tetapi tanpa sanggahan.",
    3: "Ada sanggahan, tetapi pandangan berlawanan belum dijawab dengan jelas.",
    4: "Satu pandangan berlawanan dihadirkan dan dibantah dengan jelas.",
    5: "Dua atau lebih pandangan berlawanan dihadirkan dan dibantah.",
}


def hitung_profil(paragraf: tuple[Paragraf, ...]) -> ProfilToulmin:
    """Hitung jumlah unsur, kompleksitas, dan tingkat struktur."""
    kalimat = [k for p in paragraf for k in p.kalimat]
    jumlah = {peran: sum(1 for k in kalimat if k.memuat(peran)) for peran in PERAN_TOULMIN}
    hadir = tuple(p for p in PERAN_TOULMIN if jumlah[p] > 0)
    berklaim = [p for p in paragraf if p.memuat(Peran.KLAIM)]
    kompleksitas = (
        round(
            sum(sum(1 for u in PERAN_TOULMIN if p.memuat(u)) for p in berklaim) / len(berklaim), 2
        )
        if berklaim
        else 0.0
    )
    dibantah, dibiarkan = pasangan_kontra(paragraf)
    berdasar = any(jumlah[p] for p in (Peran.DATA, Peran.JAMINAN, Peran.DUKUNGAN))
    if jumlah[Peran.KLAIM] == 0:
        tingkat = 0
    elif not berdasar:
        tingkat = 1
    elif len(dibantah) >= 2:
        tingkat = 5
    elif len(dibantah) == 1:
        tingkat = 4
    elif jumlah[Peran.SANGGAHAN] > 0:
        tingkat = 3
    else:
        tingkat = 2
    return ProfilToulmin(
        jumlah=jumlah,
        unsur_hadir=hadir,
        kompleksitas=kompleksitas,
        tingkat=tingkat,
        keterangan_tingkat=KETERANGAN_TINGKAT[tingkat],
        sanggahan_kontra=len(dibantah) + len(dibiarkan),
        sanggahan_dibantah=len(dibantah),
    )
