"""Evaluasi pengenal peran terhadap korpus beranotasi.

Korpus berisi teks yang setiap kalimatnya sudah diberi peran oleh manusia. Evaluasi
menyusun ulang teks dari kalimat-kalimat itu, menjalankan pemeriksaan, lalu
membandingkan peran utama hasil mesin dengan anotasi. Segmentasi harus menghasilkan
kalimat yang persis sama dengan anotasi; bila tidak, evaluasi berhenti dengan galat
agar angka presisi tidak dihitung dari pasangan kalimat yang salah.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Annotated

from pydantic import BaseModel, ConfigDict, Field

from nalar_kritis.inti.analisis import periksa
from nalar_kritis.inti.model import PERAN_TOULMIN, Peran

if TYPE_CHECKING:
    from collections.abc import Sequence

    from nalar_kritis.inti.leksikon import LeksikonTerkompilasi


class _Beku(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class KalimatEmas(_Beku):
    """Kalimat dengan peran hasil anotasi manusia."""

    teks: Annotated[str, Field(min_length=1)]
    peran: Peran


class TeksEmas(_Beku):
    """Satu teks dalam korpus anotasi."""

    id: Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    judul: str
    paragraf: Annotated[
        tuple[Annotated[tuple[KalimatEmas, ...], Field(min_length=1)], ...], Field(min_length=1)
    ]

    def susun(self) -> str:
        """Teks utuh: kalimat dipisah spasi, paragraf dipisah baris kosong."""
        return "\n\n".join(" ".join(k.teks for k in p) for p in self.paragraf) + "\n"


class SkorPeran(_Beku):
    """Presisi, perolehan, dan F1 untuk satu peran."""

    peran: Peran
    presisi: float
    perolehan: float
    f1: float
    dukungan: int


class HasilEvaluasi(_Beku):
    """Ringkasan evaluasi seluruh korpus."""

    jumlah_teks: int
    jumlah_kalimat: int
    akurasi: float
    makro_f1: float
    per_peran: tuple[SkorPeran, ...]
    matriks: dict[Peran, dict[Peran, int]]


class GalatSegmentasi(ValueError):
    """Segmentasi tidak menghasilkan kalimat yang sama dengan anotasi."""


def _bagi(a: int, b: int) -> float:
    return round(a / b, 4) if b else 0.0


def evaluasi(
    korpus: Sequence[TeksEmas], *, leksikon: LeksikonTerkompilasi | None = None
) -> HasilEvaluasi:
    """Bandingkan peran utama hasil mesin dengan anotasi manusia."""
    kelas = (*PERAN_TOULMIN, Peran.LAIN)
    matriks = {e: dict.fromkeys(kelas, 0) for e in kelas}
    for teks in korpus:
        laporan = periksa(teks.susun(), sumber=teks.id, leksikon=leksikon)
        emas = [k for p in teks.paragraf for k in p]
        mesin = laporan.kalimat
        if [k.teks for k in emas] != [k.teks for k in mesin]:
            msg = f"segmentasi teks {teks.id!r} tidak cocok dengan anotasi"
            raise GalatSegmentasi(msg)
        for e, m in zip(emas, mesin, strict=True):
            matriks[e.peran][m.peran] += 1
    benar = sum(matriks[k][k] for k in kelas)
    total = sum(sum(baris.values()) for baris in matriks.values())
    per_peran: list[SkorPeran] = []
    for k in PERAN_TOULMIN:
        tp = matriks[k][k]
        prediksi = sum(matriks[e][k] for e in kelas)
        dukungan = sum(matriks[k].values())
        presisi, perolehan = _bagi(tp, prediksi), _bagi(tp, dukungan)
        f1 = (
            round(2 * presisi * perolehan / (presisi + perolehan), 4)
            if presisi + perolehan
            else 0.0
        )
        per_peran.append(
            SkorPeran(peran=k, presisi=presisi, perolehan=perolehan, f1=f1, dukungan=dukungan)
        )
    dinilai = [s for s in per_peran if s.dukungan > 0]
    makro = round(sum(s.f1 for s in dinilai) / len(dinilai), 4) if dinilai else 0.0
    return HasilEvaluasi(
        jumlah_teks=len(korpus),
        jumlah_kalimat=total,
        akurasi=_bagi(benar, total),
        makro_f1=makro,
        per_peran=tuple(per_peran),
        matriks=matriks,
    )
