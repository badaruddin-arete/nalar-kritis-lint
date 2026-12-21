"""Leksikon penanda wacana: skema Pydantic, pemuatan TOML, dan kompilasi pola.

Leksikon adalah data, bukan kode. Guru atau peneliti dapat menambah penanda untuk ragam
bahasa daerah atau mata pelajaran tertentu tanpa menyentuh program, lalu memuatnya
dengan opsi ``--leksikon``. Skema menolak bobot di luar rentang, arah sanggahan pada
peran lain, kode aturan yang tidak dikenal, dan ekspresi reguler yang tidak sah.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from functools import cache
from importlib import resources
from typing import Annotated, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from nalar_kritis.inti.model import ArahSanggahan, Peran

KODE_SESAT_PIKIR = frozenset({"NK109", "NK110", "NK111", "NK112"})
"""Aturan yang polanya diambil dari bagian ``sesat_pikir`` leksikon."""

_Frasa = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=400)]


class _Beku(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


def _pola_regex(frasa: str) -> str:
    if frasa.startswith("re:"):
        return frasa[3:]
    bagian = [re.escape(k) for k in frasa.split()]
    return r"(?<!\w)" + r"\s+".join(bagian) + r"(?!\w)"


def _periksa_pola(daftar: tuple[str, ...]) -> tuple[str, ...]:
    for frasa in daftar:
        try:
            re.compile(_pola_regex(frasa), re.IGNORECASE)
        except re.error as galat:
            msg = f"pola tidak sah {frasa!r}: {galat}"
            raise ValueError(msg) from galat
    return daftar


class KelompokPenanda(_Beku):
    """Sekumpulan frasa yang memberi bobot sama pada satu peran."""

    peran: Peran
    bobot: Annotated[float, Field(gt=0.0, le=3.0)]
    pola: Annotated[tuple[_Frasa, ...], Field(min_length=1)]
    awal_saja: bool = False
    arah: ArahSanggahan | None = None

    _cek_pola = field_validator("pola")(_periksa_pola)

    @model_validator(mode="after")
    def _arah_sesuai(self) -> Self:
        if self.peran is Peran.LAIN:
            msg = "peran 'lain' tidak memakai penanda"
            raise ValueError(msg)
        if (self.arah is None) == (self.peran is Peran.SANGGAHAN):
            msg = "arah wajib diisi untuk peran sanggahan dan hanya untuk peran itu"
            raise ValueError(msg)
        return self


class PolaSesatPikir(_Beku):
    """Pola permukaan untuk satu aturan sesat pikir."""

    kode: str
    pola: Annotated[tuple[_Frasa, ...], Field(min_length=1)]

    _cek_pola = field_validator("pola")(_periksa_pola)

    @field_validator("kode")
    @classmethod
    def _kode_dikenal(cls, kode: str) -> str:
        if kode not in KODE_SESAT_PIKIR:
            msg = f"kode {kode!r} bukan aturan sesat pikir ({', '.join(sorted(KODE_SESAT_PIKIR))})"
            raise ValueError(msg)
        return kode


class Leksikon(_Beku):
    """Seluruh isi berkas leksikon."""

    versi: str
    bahasa: str = "id"
    penanda: Annotated[tuple[KelompokPenanda, ...], Field(min_length=1)]
    mutlak: tuple[_Frasa, ...] = ()
    sumber_kabur: tuple[_Frasa, ...] = ()
    sesat_pikir: tuple[PolaSesatPikir, ...] = ()
    kata_henti: tuple[_Frasa, ...] = ()

    _cek_mutlak = field_validator("mutlak", "sumber_kabur")(_periksa_pola)

    @model_validator(mode="after")
    def _klaim_wajib(self) -> Self:
        if not any(k.peran is Peran.KLAIM for k in self.penanda):
            msg = "leksikon wajib memuat paling sedikit satu kelompok penanda klaim"
            raise ValueError(msg)
        return self


@dataclass(frozen=True, slots=True)
class PolaTerkompilasi:
    """Satu frasa yang sudah dikompilasi beserta asal kelompoknya."""

    frasa: str
    regex: re.Pattern[str]
    peran: Peran
    bobot: float
    awal_saja: bool
    arah: ArahSanggahan | None


@dataclass(frozen=True, slots=True)
class LeksikonTerkompilasi:
    """Leksikon siap pakai: semua pola sudah dikompilasi sekali."""

    sumber: Leksikon
    penanda: tuple[PolaTerkompilasi, ...]
    mutlak: tuple[tuple[str, re.Pattern[str]], ...]
    sumber_kabur: tuple[tuple[str, re.Pattern[str]], ...]
    sesat_pikir: dict[str, tuple[re.Pattern[str], ...]]
    kata_henti: frozenset[str]


def _kompilasi_daftar(daftar: tuple[str, ...]) -> tuple[tuple[str, re.Pattern[str]], ...]:
    return tuple((f, re.compile(_pola_regex(f), re.IGNORECASE)) for f in daftar)


def kompilasi(leksikon: Leksikon) -> LeksikonTerkompilasi:
    """Kompilasi seluruh pola leksikon."""
    penanda = tuple(
        PolaTerkompilasi(
            frasa=frasa,
            regex=re.compile(_pola_regex(frasa), re.IGNORECASE),
            peran=kelompok.peran,
            bobot=kelompok.bobot,
            awal_saja=kelompok.awal_saja,
            arah=kelompok.arah,
        )
        for kelompok in leksikon.penanda
        for frasa in kelompok.pola
    )
    sesat: dict[str, list[re.Pattern[str]]] = {}
    for kelompok_sp in leksikon.sesat_pikir:
        sesat.setdefault(kelompok_sp.kode, []).extend(
            re.compile(_pola_regex(f), re.IGNORECASE) for f in kelompok_sp.pola
        )
    return LeksikonTerkompilasi(
        sumber=leksikon,
        penanda=penanda,
        mutlak=_kompilasi_daftar(leksikon.mutlak),
        sumber_kabur=_kompilasi_daftar(leksikon.sumber_kabur),
        sesat_pikir={k: tuple(v) for k, v in sesat.items()},
        kata_henti=frozenset(k.lower() for k in leksikon.kata_henti),
    )


def muat_leksikon(teks_toml: str) -> Leksikon:
    """Urai dan validasi leksikon dari teks TOML."""
    return Leksikon.model_validate(tomllib.loads(teks_toml))


@cache
def leksikon_bawaan() -> LeksikonTerkompilasi:
    """Leksikon bawaan paket, dimuat dari ``nalar_kritis/leksikon/penanda.toml``."""
    teks = resources.files("nalar_kritis.leksikon").joinpath("penanda.toml").read_text("utf-8")
    return kompilasi(muat_leksikon(teks))
