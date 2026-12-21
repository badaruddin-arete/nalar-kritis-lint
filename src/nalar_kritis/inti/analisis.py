"""Alur pemeriksaan lengkap: segmentasi, peran, tesis, aturan, dan profil."""

from __future__ import annotations

from typing import TYPE_CHECKING

from nalar_kritis._versi import VERSI
from nalar_kritis.inti.aturan import ATURAN, Konteks, jalankan_aturan
from nalar_kritis.inti.leksikon import LeksikonTerkompilasi, leksikon_bawaan
from nalar_kritis.inti.model import Kalimat, Laporan, Paragraf, Peran, Temuan
from nalar_kritis.inti.peran import cari_penanda, tentukan_peran
from nalar_kritis.inti.profil import hitung_profil
from nalar_kritis.inti.segmentasi import PetaBaris, segmentasi

if TYPE_CHECKING:
    from collections.abc import Iterable

KEYAKINAN_KALIMAT_TOPIK = 0.35
_PENDUKUNG = (Peran.DATA, Peran.JAMINAN, Peran.DUKUNGAN)


def _kalimat_topik(kalimat: list[Kalimat]) -> list[Kalimat]:
    """Kalimat pertama tanpa penanda di paragraf yang berisi dukungan dibaca sebagai klaim.

    Pola ini mengikuti kebiasaan paragraf argumentasi: kalimat topik menyatakan
    gagasan, kalimat berikutnya menopangnya.
    """
    if len(kalimat) < 2 or kalimat[0].peran is not Peran.LAIN:
        return kalimat
    if not any(k.memuat(p) for k in kalimat[1:] for p in _PENDUKUNG):
        return kalimat
    topik = kalimat[0].model_copy(
        update={
            "peran": Peran.KLAIM,
            "keyakinan": KEYAKINAN_KALIMAT_TOPIK,
            "alasan": "kalimat topik: kalimat pertama paragraf yang ditopang kalimat sesudahnya",
        }
    )
    return [topik, *kalimat[1:]]


def _pilih_tesis(paragraf: tuple[Paragraf, ...]) -> int | None:
    def terbaik(p: Paragraf, *, akhir_menang: bool) -> int | None:
        calon = [k for k in p.kalimat if k.memuat(Peran.KLAIM)]
        if not calon:
            return None
        arah = 1 if akhir_menang else -1
        return max(
            calon, key=lambda k: (k.peran is Peran.KLAIM, k.keyakinan, arah * k.indeks)
        ).indeks

    if not paragraf:
        return None
    if len(paragraf) == 1:
        return terbaik(paragraf[0], akhir_menang=False)
    pembuka = terbaik(paragraf[0], akhir_menang=True)
    return pembuka if pembuka is not None else terbaik(paragraf[-1], akhir_menang=False)


def periksa(
    teks: str,
    *,
    sumber: str = "<teks>",
    leksikon: LeksikonTerkompilasi | None = None,
    abaikan: Iterable[str] = (),
) -> Laporan:
    """Periksa struktur argumen satu teks dan kembalikan laporan lengkap.

    ``abaikan`` berisi kode aturan yang tidak ingin dilaporkan, misalnya ``{"NK114"}``.
    Kode yang tidak dikenal menimbulkan ``ValueError`` agar salah ketik tidak diam-diam
    mematikan pemeriksaan.
    """
    abaikan_set = frozenset(abaikan)
    tidak_dikenal = abaikan_set - ATURAN.keys()
    if tidak_dikenal:
        msg = f"kode aturan tidak dikenal: {', '.join(sorted(tidak_dikenal))}"
        raise ValueError(msg)
    leks = leksikon if leksikon is not None else leksikon_bawaan()
    hasil = segmentasi(teks)
    per_paragraf: dict[int, list[Kalimat]] = {}
    for indeks, seg in enumerate(hasil.segmen):
        hp = tentukan_peran(cari_penanda(hasil.tersamar, seg.rentang, leks))
        per_paragraf.setdefault(seg.paragraf, []).append(
            Kalimat(
                indeks=indeks,
                paragraf=seg.paragraf,
                teks=seg.teks,
                rentang=seg.rentang,
                peran=hp.peran,
                peran_tambahan=hp.peran_tambahan,
                arah=hp.arah,
                keyakinan=hp.keyakinan,
                penanda=hp.penanda,
                alasan=hp.alasan,
            )
        )
    paragraf = tuple(
        Paragraf(indeks=i, rentang=r, kalimat=tuple(_kalimat_topik(per_paragraf[i])))
        for i, r in enumerate(hasil.paragraf)
    )
    tesis = _pilih_tesis(paragraf)
    peta = PetaBaris(teks)
    temuan = tuple(
        Temuan(
            kode=t.kode,
            nama=ATURAN[t.kode].nama,
            keparahan=ATURAN[t.kode].keparahan,
            kategori=ATURAN[t.kode].kategori,
            pesan=t.pesan,
            saran=ATURAN[t.kode].saran,
            rentang=t.rentang,
            mulai=peta.posisi(t.rentang.awal),
            selesai=peta.posisi(t.rentang.akhir),
            kalimat=t.kalimat,
            paragraf=t.paragraf,
        )
        for t in jalankan_aturan(Konteks(paragraf, tesis, leks, hasil.tersamar))
        if t.kode not in abaikan_set
    )
    return Laporan(
        sumber=sumber,
        judul=hasil.judul,
        paragraf=paragraf,
        tesis=tesis,
        temuan=temuan,
        profil=hitung_profil(paragraf),
        versi=VERSI,
    )
