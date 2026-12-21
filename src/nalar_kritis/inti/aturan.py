"""Katalog aturan pemeriksaan dan fungsi pemeriksanya.

Aturan dibagi empat kategori: struktur argumen, kecukupan bukti, sesat pikir yang
tampak di permukaan bahasa, dan kejelasan kalimat. Setiap aturan menulis pesan yang
menunjuk masalah, saran perbaikan yang dapat dikerjakan siswa, dan rujukan bila ada.

Aturan sesat pikir (NK109 sampai NK112) bersifat heuristik permukaan: aturan itu
menandai pola kalimat yang sering menyertai sesat pikir, bukan membuktikan bahwa
penalaran penulis keliru. Karena itu keparahannya selalu ``saran``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from nalar_kritis.inti.model import (
    ArahSanggahan,
    Kalimat,
    Kategori,
    Keparahan,
    Paragraf,
    Peran,
    Rentang,
)

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from nalar_kritis.inti.leksikon import LeksikonTerkompilasi

BATAS_KATA_KALIMAT = 40
"""Kalimat lebih panjang dari ini ditandai NK114."""

AMBANG_MELINGKAR = 0.6
"""Kemiripan Jaccard kata isi minimal agar dukungan dianggap mengulang klaim."""

_PENDUKUNG: tuple[Peran, ...] = (Peran.DATA, Peran.JAMINAN, Peran.DUKUNGAN)
_IDENTITAS_SUMBER = re.compile(
    r"(?:\b(?:19|20)\d{2}\b|\((?-i:[A-Z])[^()]*\)|(?-i:\b[A-Z]{2,}\b)|"
    r"\b(?:oleh|dari|milik)\s+(?-i:[A-Z]))",
    re.IGNORECASE,
)
_PENELITIAN_KABUR = re.compile(
    r"(?<!\w)(?:penelitian|riset|studi|survei|para\s+peneliti)\s+"
    r"(?:\w+\s+){0,2}?(?:membuktikan|menunjukkan|mengatakan|menyebutkan)(?!\w)",
    re.IGNORECASE,
)
_KATA = re.compile(r"[0-9A-Za-zÀ-ÿ]+(?:-[0-9A-Za-zÀ-ÿ]+)*")


@dataclass(frozen=True, slots=True)
class Aturan:
    """Metadata satu aturan pemeriksaan."""

    kode: str
    nama: str
    judul: str
    keparahan: Keparahan
    kategori: Kategori
    penjelasan: str
    saran: str
    rujukan: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class TemuanMentah:
    """Temuan sebelum posisi baris dan kolom dihitung."""

    kode: str
    pesan: str
    rentang: Rentang
    kalimat: int | None
    paragraf: int | None


@dataclass(frozen=True, slots=True)
class Konteks:
    """Bahan yang dibaca seluruh aturan."""

    paragraf: tuple[Paragraf, ...]
    tesis: int | None
    leksikon: LeksikonTerkompilasi
    tersamar: str

    @property
    def kalimat(self) -> tuple[Kalimat, ...]:
        """Seluruh kalimat secara berurutan."""
        return tuple(k for p in self.paragraf for k in p.kalimat)

    def paragraf_isi(self) -> tuple[Paragraf, ...]:
        """Paragraf isi: semua paragraf kecuali pembuka dan penutup bila ada tiga atau lebih."""
        if len(self.paragraf) >= 3:
            return self.paragraf[1:-1]
        return self.paragraf


ATURAN: dict[str, Aturan] = {
    a.kode: a
    for a in (
        Aturan(
            "NK101",
            "tanpa-klaim",
            "Teks tidak memuat klaim",
            Keparahan.GALAT,
            Kategori.STRUKTUR,
            "Argumen selalu berpusat pada klaim, yaitu pendirian yang ingin diterima pembaca. "
            "Tanpa klaim, data dan contoh tidak mengarah ke mana pun.",
            "Tulis satu kalimat yang menyatakan pendirianmu dengan jelas, misalnya dengan "
            "'Menurut saya, ...' atau 'Oleh karena itu, sekolah sebaiknya ...'.",
            ("toulmin2003",),
        ),
        Aturan(
            "NK102",
            "tesis-tidak-tegas",
            "Pendirian utama tidak muncul di pembuka atau penutup",
            Keparahan.PERINGATAN,
            Kategori.STRUKTUR,
            "Pada teks argumentasi bertingkat paragraf, pembaca mencari pendirian utama (tesis) "
            "di paragraf pembuka dan menemukannya kembali di penutup.",
            "Nyatakan pendirian utama di akhir paragraf pembuka, lalu tegaskan lagi di penutup.",
            ("stab2017",),
        ),
        Aturan(
            "NK103",
            "klaim-tanpa-data",
            "Klaim di paragraf ini belum didukung data",
            Keparahan.PERINGATAN,
            Kategori.BUKTI,
            "Klaim yang berdiri tanpa data atau rujukan meminta pembaca percaya begitu saja. "
            "Kajian esai siswa berulang kali menemukan pola klaim yang hanya diikuti klaim lain.",
            "Tambahkan fakta, angka, contoh, atau rujukan yang dapat diperiksa pembaca.",
            ("toulmin2003", "turos2025", "sundari2021"),
        ),
        Aturan(
            "NK104",
            "data-tanpa-jaminan",
            "Hubungan data dengan klaim belum dijelaskan",
            Keparahan.SARAN,
            Kategori.BUKTI,
            "Jaminan (warrant) menjelaskan mengapa data mendukung klaim. Jaminan sering "
            "tersirat, tetapi pembaca pemula terbantu bila hubungan itu ditulis.",
            "Tambahkan kalimat penghubung, misalnya 'Hal ini berarti ...' atau "
            "'Jika ..., maka ...'.",
            ("toulmin2003", "chuang2022"),
        ),
        Aturan(
            "NK105",
            "tanpa-sanggahan",
            "Teks belum mempertimbangkan pandangan lain",
            Keparahan.PERINGATAN,
            Kategori.STRUKTUR,
            "Argumen yang matang menghadirkan pandangan berlawanan lalu menjawabnya. Unsur ini "
            "paling jarang muncul pada esai siswa, termasuk penulis Indonesia.",
            "Tulis satu pandangan yang berbeda ('Sebagian orang berpendapat ...'), lalu jelaskan "
            "mengapa pendirianmu tetap lebih kuat ('Namun, ...').",
            ("osborne2004", "turos2025", "sundari2021"),
        ),
        Aturan(
            "NK106",
            "kontra-tak-dibantah",
            "Pandangan berlawanan disebut tetapi tidak dijawab",
            Keparahan.PERINGATAN,
            Kategori.STRUKTUR,
            "Menyebut pandangan berlawanan tanpa menjawabnya dapat melemahkan klaim sendiri. "
            "Tingkat argumentasi naik ketika sanggahan dijawab secara jelas.",
            "Setelah kalimat ini, tambahkan bantahan yang menunjukkan kelemahan atau batas "
            "pandangan tersebut.",
            ("osborne2004",),
        ),
        Aturan(
            "NK107",
            "generalisasi-mutlak",
            "Klaim mutlak tanpa pembatas",
            Keparahan.PERINGATAN,
            Kategori.NALAR,
            "Kata seperti 'selalu', 'semua', atau 'pasti' membuat klaim runtuh oleh satu "
            "contoh tandingan. Toulmin menyebut pembatas (qualifier) sebagai penanda "
            "kekuatan klaim.",
            "Batasi klaim sesuai buktinya, misalnya 'sebagian besar', 'cenderung', atau "
            "'dalam kondisi tertentu'.",
            ("toulmin2003", "turos2025"),
        ),
        Aturan(
            "NK108",
            "sumber-kabur",
            "Sumber informasi tidak dapat ditelusuri",
            Keparahan.PERINGATAN,
            Kategori.BUKTI,
            "Ungkapan seperti 'katanya', 'menurut para ahli', atau 'penelitian membuktikan' "
            "tanpa nama dan tahun tidak memberi pembaca cara untuk memeriksa kebenarannya.",
            "Sebutkan siapa sumbernya, kapan, dan di mana, misalnya 'Survei BPS (2023) "
            "menunjukkan ...'.",
            ("toulmin2003",),
        ),
        Aturan(
            "NK109",
            "ad-populum",
            "Kebenaran disimpulkan dari banyaknya pendukung",
            Keparahan.SARAN,
            Kategori.NALAR,
            "Banyaknya orang yang melakukan atau menyetujui sesuatu tidak dengan sendirinya "
            "membuktikan bahwa hal itu benar atau baik.",
            "Ganti alasan jumlah pendukung dengan alasan yang menjelaskan manfaat atau akibat.",
        ),
        Aturan(
            "NK110",
            "dilema-palsu",
            "Pilihan dibatasi menjadi dua tanpa alasan",
            Keparahan.SARAN,
            Kategori.NALAR,
            "Menyajikan hanya dua kemungkinan menyembunyikan pilihan lain yang mungkin lebih baik.",
            "Periksa apakah ada pilihan ketiga, lalu jelaskan mengapa pilihan yang kamu dukung "
            "tetap paling tepat.",
        ),
        Aturan(
            "NK111",
            "lereng-licin",
            "Rangkaian akibat ekstrem tanpa bukti tiap langkah",
            Keparahan.SARAN,
            Kategori.NALAR,
            "Klaim bahwa satu langkah kecil pasti berujung bencana membutuhkan bukti untuk "
            "setiap mata rantai akibatnya.",
            "Tunjukkan bukti untuk setiap langkah akibat, atau batasi klaim pada akibat yang "
            "benar-benar didukung data.",
        ),
        Aturan(
            "NK112",
            "serangan-pribadi",
            "Pribadi lawan diserang, bukan argumennya",
            Keparahan.SARAN,
            Kategori.NALAR,
            "Menilai pendapat dari latar belakang atau sifat orangnya tidak menjawab isi "
            "pendapat itu.",
            "Tanggapi isi pendapatnya: alasan apa yang lemah dan bukti apa yang bertentangan.",
        ),
        Aturan(
            "NK113",
            "penalaran-melingkar",
            "Alasan hanya mengulang klaim",
            Keparahan.PERINGATAN,
            Kategori.NALAR,
            "Alasan yang isinya hampir sama dengan klaim tidak menambah dukungan, hanya "
            "mengulang pendirian dengan kata lain.",
            "Ganti kalimat ini dengan data, contoh, atau penjelasan yang membawa informasi baru.",
            ("toulmin2003",),
        ),
        Aturan(
            "NK114",
            "kalimat-terlalu-panjang",
            "Kalimat terlalu panjang untuk diikuti",
            Keparahan.SARAN,
            Kategori.KEJELASAN,
            f"Kalimat lebih dari {BATAS_KATA_KALIMAT} kata menyulitkan pembaca menemukan "
            "hubungan antara klaim dan alasannya.",
            "Pecah menjadi dua atau tiga kalimat; letakkan klaim dan alasannya di kalimat "
            "terpisah.",
        ),
        Aturan(
            "NK115",
            "penutup-tanpa-simpulan",
            "Paragraf penutup tidak menegaskan pendirian",
            Keparahan.SARAN,
            Kategori.STRUKTUR,
            "Penutup yang hanya merangkum fakta membuat pembaca menyimpulkan sendiri, dan "
            "simpulannya bisa berbeda dari maksud penulis.",
            "Akhiri dengan penegasan pendirian, misalnya 'Dengan demikian, ...'.",
            ("stab2017",),
        ),
    )
}


def _temuan_kalimat(kode: str, pesan: str, kalimat: Kalimat) -> TemuanMentah:
    return TemuanMentah(kode, pesan, kalimat.rentang, kalimat.indeks, kalimat.paragraf)


def _ringkas(teks: str, batas: int = 60) -> str:
    teks = teks.rstrip(".!?…")
    if len(teks) <= batas:
        return teks
    potong = teks[: batas - 1]
    spasi = potong.rfind(" ")
    if spasi > batas // 2:
        potong = potong[:spasi]
    return potong.rstrip(" ,;:") + "…"


def _nk101(k: Konteks) -> Iterator[TemuanMentah]:
    semua = k.kalimat
    if semua and not any(x.memuat(Peran.KLAIM) for x in semua):
        yield _temuan_kalimat(
            "NK101",
            "Tidak satu pun kalimat dikenali sebagai klaim atau pendirian penulis.",
            semua[0],
        )


def _nk102(k: Konteks) -> Iterator[TemuanMentah]:
    if len(k.paragraf) < 2 or k.tesis is not None:
        return
    klaim = [x for x in k.kalimat if x.memuat(Peran.KLAIM)]
    if klaim:
        yield _temuan_kalimat(
            "NK102",
            "Klaim hanya muncul di paragraf isi; pembuka dan penutup tidak menyatakan pendirian.",
            klaim[0],
        )


def _nk103_nk104(k: Konteks) -> Iterator[TemuanMentah]:
    for p in k.paragraf_isi():
        klaim = [x for x in p.kalimat if x.memuat(Peran.KLAIM)]
        if not klaim:
            continue
        ada_data = p.memuat(Peran.DATA) or p.memuat(Peran.DUKUNGAN)
        if not ada_data:
            yield _temuan_kalimat(
                "NK103",
                f"Klaim '{_ringkas(klaim[0].teks)}' tidak diikuti data, contoh, atau rujukan.",
                klaim[0],
            )
        elif not (p.memuat(Peran.JAMINAN) or p.memuat(Peran.DUKUNGAN)):
            data = next(x for x in p.kalimat if x.memuat(Peran.DATA))
            yield _temuan_kalimat(
                "NK104",
                "Data di paragraf ini belum dihubungkan secara eksplisit dengan klaimnya.",
                data,
            )


def _nk105(k: Konteks) -> Iterator[TemuanMentah]:
    semua = k.kalimat
    if len(semua) < 4 or not any(x.memuat(Peran.KLAIM) for x in semua):
        return
    if not any(x.memuat(Peran.SANGGAHAN) for x in semua):
        sasaran = semua[k.tesis] if k.tesis is not None else semua[0]
        yield _temuan_kalimat(
            "NK105",
            "Tidak ada kalimat yang menghadirkan atau menjawab pandangan berlawanan.",
            sasaran,
        )


def pasangan_kontra(paragraf: tuple[Paragraf, ...]) -> tuple[list[Kalimat], list[Kalimat]]:
    """Pisahkan kalimat kontra menjadi yang dibantah dan yang dibiarkan."""
    dibantah: list[Kalimat] = []
    dibiarkan: list[Kalimat] = []
    for p in paragraf:
        for i, x in enumerate(p.kalimat):
            if not (x.memuat(Peran.SANGGAHAN) and x.arah is ArahSanggahan.KONTRA):
                continue
            dalam_kalimat = any(t.arah is ArahSanggahan.BANTAHAN for t in x.penanda)
            sesudahnya = any(
                y.memuat(Peran.SANGGAHAN) and y.arah is ArahSanggahan.BANTAHAN
                for y in p.kalimat[i + 1 :]
            )
            (dibantah if dalam_kalimat or sesudahnya else dibiarkan).append(x)
    return dibantah, dibiarkan


def _nk106(k: Konteks) -> Iterator[TemuanMentah]:
    _, dibiarkan = pasangan_kontra(k.paragraf)
    for x in dibiarkan:
        yield _temuan_kalimat(
            "NK106",
            "Pandangan berlawanan pada kalimat ini tidak dijawab di paragraf yang sama.",
            x,
        )


def _cocok_pertama(
    pola: tuple[tuple[str, re.Pattern[str]], ...], teks: str, rentang: Rentang
) -> re.Match[str] | None:
    hasil = [m for _, r in pola if (m := r.search(teks, rentang.awal, rentang.akhir))]
    return min(hasil, key=lambda m: m.start(), default=None)


def _nk107(k: Konteks) -> Iterator[TemuanMentah]:
    for x in k.kalimat:
        if not (x.memuat(Peran.KLAIM) or x.memuat(Peran.DATA)) or x.memuat(Peran.KUALIFIKASI):
            continue
        m = _cocok_pertama(k.leksikon.mutlak, k.tersamar, x.rentang)
        if m is not None:
            yield TemuanMentah(
                "NK107",
                f"Kata '{' '.join(m.group().split())}' membuat klaim berlaku tanpa pengecualian.",
                Rentang(awal=m.start(), akhir=m.end()),
                x.indeks,
                x.paragraf,
            )


def _nk108(k: Konteks) -> Iterator[TemuanMentah]:
    for x in k.kalimat:
        m = _cocok_pertama(k.leksikon.sumber_kabur, k.tersamar, x.rentang)
        if m is None:
            m = _PENELITIAN_KABUR.search(k.tersamar, x.rentang.awal, x.rentang.akhir)
            if m is not None and _IDENTITAS_SUMBER.search(
                k.tersamar, x.rentang.awal, x.rentang.akhir
            ):
                m = None
        if m is not None:
            yield TemuanMentah(
                "NK108",
                f"'{' '.join(m.group().split())}' tidak menyebut sumber yang dapat diperiksa.",
                Rentang(awal=m.start(), akhir=m.end()),
                x.indeks,
                x.paragraf,
            )


_PESAN_SESAT_PIKIR = {
    "NK109": "Pola ini menyimpulkan kebenaran dari banyaknya orang yang setuju atau melakukan.",
    "NK110": "Pola ini membatasi pilihan menjadi dua tanpa menimbang kemungkinan lain.",
    "NK111": "Pola ini menarik rangkaian akibat ekstrem tanpa bukti untuk tiap langkahnya.",
    "NK112": "Pola ini menilai pendapat dari pribadi orangnya, bukan dari alasannya.",
}


def _sesat_pikir(k: Konteks) -> Iterator[TemuanMentah]:
    for x in k.kalimat:
        for kode, daftar in sorted(k.leksikon.sesat_pikir.items()):
            hasil = [
                m for r in daftar if (m := r.search(k.tersamar, x.rentang.awal, x.rentang.akhir))
            ]
            if hasil:
                m = min(hasil, key=lambda m: m.start())
                yield TemuanMentah(
                    kode,
                    _PESAN_SESAT_PIKIR[kode],
                    Rentang(awal=m.start(), akhir=m.end()),
                    x.indeks,
                    x.paragraf,
                )


def kata_isi(teks: str, kata_henti: frozenset[str]) -> frozenset[str]:
    """Himpunan kata isi: huruf kecil, tanpa kata henti, akhiran -nya dilepas."""
    hasil: set[str] = set()
    for kata in _KATA.findall(teks.lower()):
        dasar = kata.removesuffix("nya") if len(kata) > 5 else kata
        if len(dasar) >= 3 and dasar not in kata_henti:
            hasil.add(dasar)
    return frozenset(hasil)


def jaccard(a: frozenset[str], b: frozenset[str]) -> float:
    """Kemiripan Jaccard dua himpunan; nol bila keduanya kosong."""
    gabungan = a | b
    return len(a & b) / len(gabungan) if gabungan else 0.0


def _nk113(k: Konteks) -> Iterator[TemuanMentah]:
    henti = k.leksikon.kata_henti
    semua = k.kalimat
    tesis = semua[k.tesis] if k.tesis is not None else None
    for p in k.paragraf:
        klaim = [x for x in p.kalimat if x.peran is Peran.KLAIM]
        if tesis is not None and tesis not in klaim:
            klaim.append(tesis)
        for x in p.kalimat:
            if x.peran not in _PENDUKUNG:
                continue
            isi = kata_isi(x.teks, henti)
            if len(isi) < 3:
                continue
            for c in klaim:
                isi_klaim = kata_isi(c.teks, henti)
                if len(isi_klaim) >= 3 and jaccard(isi, isi_klaim) >= AMBANG_MELINGKAR:
                    yield _temuan_kalimat(
                        "NK113",
                        f"Alasan ini hampir sama isinya dengan klaim '{_ringkas(c.teks)}'.",
                        x,
                    )
                    break


def _nk114(k: Konteks) -> Iterator[TemuanMentah]:
    for x in k.kalimat:
        if x.jumlah_kata > BATAS_KATA_KALIMAT:
            yield _temuan_kalimat("NK114", f"Kalimat ini terdiri atas {x.jumlah_kata} kata.", x)


def _nk115(k: Konteks) -> Iterator[TemuanMentah]:
    if len(k.paragraf) < 3:
        return
    penutup = k.paragraf[-1]
    if not penutup.memuat(Peran.KLAIM):
        yield _temuan_kalimat(
            "NK115",
            "Paragraf terakhir tidak memuat kalimat yang menegaskan pendirian.",
            penutup.kalimat[0],
        )


PEMERIKSA: tuple[Callable[[Konteks], Iterator[TemuanMentah]], ...] = (
    _nk101,
    _nk102,
    _nk103_nk104,
    _nk105,
    _nk106,
    _nk107,
    _nk108,
    _sesat_pikir,
    _nk113,
    _nk114,
    _nk115,
)


def jalankan_aturan(konteks: Konteks) -> list[TemuanMentah]:
    """Jalankan semua pemeriksa dan urutkan temuan menurut posisi lalu kode."""
    hasil = [t for periksa in PEMERIKSA for t in periksa(konteks)]
    return sorted(hasil, key=lambda t: (t.rentang.awal, t.kode))
