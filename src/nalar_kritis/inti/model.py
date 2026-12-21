"""Model data inti: peran Toulmin, satuan teks, temuan, dan laporan pemeriksaan.

Seluruh model memakai Pydantic v2 dalam mode beku (*frozen*) dan menolak medan tambahan,
sehingga laporan yang sama selalu menghasilkan JSON yang sama.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Peran(StrEnum):
    """Enam unsur argumen menurut Toulmin, ditambah kalimat non-argumentatif."""

    KLAIM = "klaim"
    DATA = "data"
    JAMINAN = "jaminan"
    DUKUNGAN = "dukungan"
    KUALIFIKASI = "kualifikasi"
    SANGGAHAN = "sanggahan"
    LAIN = "lain"


PERAN_TOULMIN: tuple[Peran, ...] = (
    Peran.KLAIM,
    Peran.DATA,
    Peran.JAMINAN,
    Peran.DUKUNGAN,
    Peran.KUALIFIKASI,
    Peran.SANGGAHAN,
)
"""Urutan baku keenam unsur, dipakai untuk tabel, grafik, dan pemutusan seri skor."""


class ArahSanggahan(StrEnum):
    """Dua fungsi kalimat sanggahan dalam teks argumentasi siswa."""

    KONTRA = "kontra"
    """Penulis menghadirkan pandangan yang berlawanan dengan klaimnya."""

    BANTAHAN = "bantahan"
    """Penulis menjawab atau membatasi pandangan yang berlawanan."""


class Keparahan(StrEnum):
    """Tingkat keparahan temuan, dari yang paling menentukan."""

    GALAT = "galat"
    PERINGATAN = "peringatan"
    SARAN = "saran"

    @property
    def bobot(self) -> int:
        """Urutan numerik: galat 3, peringatan 2, saran 1."""
        return {Keparahan.GALAT: 3, Keparahan.PERINGATAN: 2, Keparahan.SARAN: 1}[self]


class Kategori(StrEnum):
    """Kelompok aturan pemeriksaan."""

    STRUKTUR = "struktur"
    BUKTI = "bukti"
    NALAR = "nalar"
    KEJELASAN = "kejelasan"


class _Beku(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Rentang(_Beku):
    """Rentang setengah terbuka ``[awal, akhir)`` dalam titik kode teks asli."""

    awal: Annotated[int, Field(ge=0)]
    akhir: Annotated[int, Field(ge=0)]

    @model_validator(mode="after")
    def _urut(self) -> Self:
        if self.akhir < self.awal:
            msg = f"akhir ({self.akhir}) tidak boleh lebih kecil dari awal ({self.awal})"
            raise ValueError(msg)
        return self

    @property
    def panjang(self) -> int:
        """Jumlah titik kode dalam rentang."""
        return self.akhir - self.awal


class Posisi(_Beku):
    """Posisi baris dan kolom, keduanya dihitung mulai 1, kolom dalam titik kode."""

    baris: Annotated[int, Field(ge=1)]
    kolom: Annotated[int, Field(ge=1)]


class Penanda(_Beku):
    """Penanda wacana yang cocok di dalam sebuah kalimat."""

    peran: Peran
    frasa: str
    rentang: Rentang
    bobot: float
    arah: ArahSanggahan | None = None


class Kalimat(_Beku):
    """Satu kalimat beserta peran Toulmin yang dikenali."""

    indeks: Annotated[int, Field(ge=0)]
    paragraf: Annotated[int, Field(ge=0)]
    teks: str
    rentang: Rentang
    peran: Peran = Peran.LAIN
    peran_tambahan: tuple[Peran, ...] = ()
    arah: ArahSanggahan | None = None
    keyakinan: Annotated[float, Field(ge=0.0, le=1.0)] = 0.0
    penanda: tuple[Penanda, ...] = ()
    alasan: str = ""

    def memuat(self, peran: Peran) -> bool:
        """Benar bila peran menjadi peran utama atau peran tambahan kalimat."""
        return self.peran is peran or peran in self.peran_tambahan

    @property
    def jumlah_kata(self) -> int:
        """Jumlah kata yang dipisahkan spasi."""
        return len(self.teks.split())


class Paragraf(_Beku):
    """Satu paragraf dan kalimat-kalimat di dalamnya."""

    indeks: Annotated[int, Field(ge=0)]
    rentang: Rentang
    kalimat: tuple[Kalimat, ...]

    def memuat(self, peran: Peran) -> bool:
        """Benar bila ada kalimat dengan peran itu di paragraf ini."""
        return any(k.memuat(peran) for k in self.kalimat)


class Temuan(_Beku):
    """Satu hasil pemeriksaan yang menunjuk lokasi di teks."""

    kode: str
    nama: str
    keparahan: Keparahan
    kategori: Kategori
    pesan: str
    saran: str
    rentang: Rentang
    mulai: Posisi
    selesai: Posisi
    kalimat: int | None = None
    paragraf: int | None = None


class ProfilToulmin(_Beku):
    """Ringkasan kehadiran unsur Toulmin dan tingkat struktur argumen."""

    jumlah: dict[Peran, int]
    unsur_hadir: tuple[Peran, ...]
    kompleksitas: Annotated[float, Field(ge=0.0)]
    tingkat: Annotated[int, Field(ge=0, le=5)]
    keterangan_tingkat: str
    sanggahan_kontra: int
    sanggahan_dibantah: int


class Laporan(_Beku):
    """Hasil lengkap pemeriksaan satu teks."""

    sumber: str
    judul: str | None
    paragraf: tuple[Paragraf, ...]
    tesis: int | None
    temuan: tuple[Temuan, ...]
    profil: ProfilToulmin
    versi: str

    @property
    def kalimat(self) -> tuple[Kalimat, ...]:
        """Seluruh kalimat secara berurutan."""
        return tuple(k for p in self.paragraf for k in p.kalimat)

    def jumlah_temuan(self, keparahan: Keparahan) -> int:
        """Banyak temuan dengan keparahan tertentu."""
        return sum(1 for t in self.temuan if t.keparahan is keparahan)
