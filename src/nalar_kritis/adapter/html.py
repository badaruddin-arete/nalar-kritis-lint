"""Laporan HTML beranotasi dan situs statis untuk GitHub Pages.

Seluruh teks dari berkas masukan melewati ``html.escape``. Halaman tidak memuat skrip,
fon, atau sumber daya eksternal, dan kebijakan CSP dipasang lewat tag ``meta``.
"""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
from typing import TYPE_CHECKING

from nalar_kritis._versi import VERSI
from nalar_kritis.adapter.gaya import CSS
from nalar_kritis.adapter.keluaran import URL_REPO
from nalar_kritis.inti.aturan import ATURAN
from nalar_kritis.inti.model import PERAN_TOULMIN, Kalimat, Laporan, Peran, Temuan
from nalar_kritis.inti.rujukan import RUJUKAN

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

CSP = "default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; form-action 'none'"

NAMA_PERAN = {
    Peran.KLAIM: "Klaim",
    Peran.DATA: "Data",
    Peran.JAMINAN: "Jaminan",
    Peran.DUKUNGAN: "Dukungan",
    Peran.KUALIFIKASI: "Kualifikasi",
    Peran.SANGGAHAN: "Sanggahan",
    Peran.LAIN: "Tanpa peran",
}


def _halaman(judul: str, isi: str, *, deskripsi: str) -> str:
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="description" content="{escape(deskripsi)}">
<title>{escape(judul)}</title>
<style>{CSS}</style>
</head>
<body>
<a class="lewati" href="#isi">Langsung ke isi</a>
<header class="kepala"><div class="bingkai"><nav class="utama" aria-label="Navigasi utama">
<a class="merek" href="index.html">nalar-kritis-lint</a>
<ul><li><a href="index.html">Contoh</a></li><li><a href="aturan.html">Aturan</a></li><li><a href="{URL_REPO}">Kode sumber</a></li></ul>
</nav></div></header>
<main id="isi" class="bingkai">
{isi}
</main>
<footer><div class="bingkai">nalar-kritis-lint {VERSI}. Kode di bawah Apache-2.0, dokumentasi dan teks contoh di bawah CC BY 4.0. Hasil pemeriksaan adalah umpan balik formatif, bukan nilai.</div></footer>
</body>
</html>
"""


def _label_peran(k: Kalimat) -> str:
    nama = NAMA_PERAN[k.peran]
    if k.arah is not None:
        nama += f" ({k.arah.value})"
    return nama


def _kalimat_html(k: Kalimat, laporan: Laporan, nomor: dict[int, list[int]]) -> str:
    kelas = f"k k-{k.peran.value}" + (" tesis" if k.indeks == laporan.tesis else "")
    judul = f"{_label_peran(k)}"
    if k.peran_tambahan:
        judul += "; juga " + ", ".join(p.value for p in k.peran_tambahan)
    judul += f". {k.alasan}"
    label = "tesis · " + _label_peran(k) if k.indeks == laporan.tesis else _label_peran(k)
    tautan = ",".join(
        f'<a href="#t{n}" aria-label="temuan {n}">{n}</a>' for n in nomor.get(k.indeks, [])
    )
    tanda = f'<sup class="tanda">{tautan}</sup>' if tautan else ""
    return (
        f'<span class="{kelas}" title="{escape(judul)}"><span class="t">{escape(label)}</span>'
        f"{escape(k.teks)}</span>{tanda}"
    )


def _temuan_html(n: int, t: Temuan) -> str:
    return (
        f'<li id="t{n}"><span class="label {t.keparahan.value}">{t.keparahan.value}</span>'
        f'<a href="aturan.html#{t.kode}"><b>{t.kode}</b></a> '
        f'<span class="meta">baris {t.mulai.baris}, kolom {t.mulai.kolom}</span>'
        f'<p class="pesan">{n}. {escape(t.pesan)}</p><p class="anjuran">{escape(t.saran)}</p></li>'
    )


def laporan_html(laporan: Laporan) -> str:
    """Satu halaman beranotasi untuk satu teks."""
    nomor: dict[int, list[int]] = {}
    for n, t in enumerate(laporan.temuan, start=1):
        if t.kalimat is not None:
            nomor.setdefault(t.kalimat, []).append(n)
    paragraf = "\n".join(
        "<p>" + " ".join(_kalimat_html(k, laporan, nomor) for k in p.kalimat) + "</p>"
        for p in laporan.paragraf
    )
    profil = laporan.profil
    tertinggi = max([*profil.jumlah.values(), 1])
    baris_profil = "".join(
        f'<dt>{NAMA_PERAN[u]}</dt><dd><div class="batang"><span style="width:{100 * profil.jumlah[u] / tertinggi:.0f}%;background:var(--{u.value})"></span></div></dd>'
        f'<dd class="angka">{profil.jumlah[u]}</dd>'
        for u in PERAN_TOULMIN
    )
    ringkas_profil = (
        f"Rerata {profil.kompleksitas:.2f} unsur berbeda per paragraf berklaim.".replace(
            ".", ",", 1
        )
    )
    if profil.sanggahan_kontra:
        ringkas_profil += f" Pandangan lawan dibantah: {profil.sanggahan_dibantah} dari {profil.sanggahan_kontra}."
    tangga = "".join(f'<i class="{"isi" if i <= profil.tingkat else ""}"></i>' for i in range(1, 6))
    temuan = (
        '<ol class="temuan">'
        + "".join(_temuan_html(n, t) for n, t in enumerate(laporan.temuan, 1))
        + "</ol>"
        if laporan.temuan
        else "<p>Tidak ada temuan.</p>"
    )
    legenda = "".join(
        f'<span class="k k-{u.value}"><span class="t">{NAMA_PERAN[u]}</span></span>'
        for u in (*PERAN_TOULMIN, Peran.LAIN)
    )
    judul = laporan.judul or laporan.sumber
    isi = f"""
<p class="meta">{escape(laporan.sumber)}</p>
<h1>{escape(judul)}</h1>
<p class="lead">Setiap kalimat diberi label peran Toulmin; arahkan penunjuk ke kalimat untuk melihat penanda wacana yang memicunya. Pendirian utama diberi latar kuning, dan angka merah menunjuk temuan yang dirinci di bawah teks.</p>
<div class="legenda" aria-label="Legenda peran">{legenda}</div>
<div class="tata">
<div>
<article class="esai" aria-label="Teks beranotasi">{paragraf}</article>
<section class="panel temuan-panel" aria-labelledby="judul-temuan"><h2 id="judul-temuan">Temuan ({len(laporan.temuan)})</h2>{temuan}</section>
</div>
<aside class="samping">
<section class="panel" aria-labelledby="judul-tingkat"><h3 id="judul-tingkat">Tingkat struktur argumen</h3>
<div class="tingkat"><b>{profil.tingkat}</b><span>dari 5</span></div>
<div class="tangga" aria-hidden="true">{tangga}</div>
<p class="anjuran">{escape(profil.keterangan_tingkat)}</p></section>
<section class="panel" aria-labelledby="judul-profil"><h3 id="judul-profil">Profil Toulmin</h3>
<dl class="profil">{baris_profil}</dl>
<p class="anjuran">{escape(ringkas_profil)}</p></section>
</aside>
</div>"""
    return _halaman(
        f"{judul} · nalar-kritis-lint", isi, deskripsi=f"Analisis struktur argumen: {judul}"
    )


def aturan_html() -> str:
    """Katalog seluruh aturan beserta dasar ilmiahnya."""
    kartu = []
    for a in ATURAN.values():
        rujukan = "".join(
            f'<li>{escape(RUJUKAN[r].sitasi)} <a href="{RUJUKAN[r].tautan}">doi:{escape(RUJUKAN[r].doi)}</a></li>'
            for r in a.rujukan
        )
        dasar = (
            f'<ul class="rujukan">{rujukan}</ul>'
            if rujukan
            else '<p class="rujukan">Heuristik pola bahasa; tidak bersandar pada satu kajian empiris.</p>'
        )
        kartu.append(
            f'<article id="{a.kode}"><p class="meta">{a.kode} · {escape(a.nama)} · {a.kategori.value}</p>'
            f'<h3>{escape(a.judul)} <span class="label {a.keparahan.value}">{a.keparahan.value}</span></h3>'
            f"<p>{escape(a.penjelasan)}</p><p><b>Saran.</b> {escape(a.saran)}</p>{dasar}</article>"
        )
    ringkas = "".join(
        f'<tr><td class="kode"><a href="#{a.kode}">{a.kode}</a></td><td>{escape(a.judul)}</td>'
        f'<td>{a.kategori.value}</td><td><span class="label {a.keparahan.value}">{a.keparahan.value}</span></td></tr>'
        for a in ATURAN.values()
    )
    isi = f"""
<h1>Aturan pemeriksaan</h1>
<p class="lead">{len(ATURAN)} aturan dalam empat kategori: struktur argumen, kecukupan bukti, pola sesat pikir, dan kejelasan. Aturan dapat dimatikan satu per satu dengan <code>--abaikan KODE</code>.</p>
<table class="daftar-aturan"><thead><tr><th scope="col">Kode</th><th scope="col">Aturan</th><th scope="col">Kategori</th><th scope="col">Tingkat</th></tr></thead><tbody>{ringkas}</tbody></table>
<h2>Rincian dan dasar ilmiah</h2>
<div class="aturan">{"".join(kartu)}</div>"""
    return _halaman("Aturan · nalar-kritis-lint", isi, deskripsi="Katalog aturan nalar-kritis-lint")


@dataclass(frozen=True, slots=True)
class HalamanContoh:
    """Satu teks contoh di situs."""

    berkas: str
    laporan: Laporan


PENGGUNA = (
    (
        "Siswa SMA/SMK dan mahasiswa",
        "Memeriksa draf esai argumentasi sebelum dikumpulkan dan melihat kalimat mana yang belum didukung data.",
        "nalar periksa esai.md --anotasi",
    ),
    (
        "Guru dan dosen pembimbing penulisan",
        "Menyusun rekap satu kelas: tingkat struktur tiap teks dan laporan beranotasi per siswa, tanpa mengunggah tulisan ke layanan daring.",
        "nalar situs tugas/ --keluaran rekap-kelas",
    ),
    (
        "Pengelola kelas berbasis GitHub",
        "Menampilkan temuan sebagai anotasi baris pada pull request lewat GitHub code scanning.",
        "nalar periksa tugas/ --format sarif --keluaran hasil.sarif",
    ),
)


def indeks_html(contoh: Sequence[HalamanContoh], *, demo: bool = False) -> str:
    """Beranda situs: tabel teks yang diperiksa, ditambah penjelasan alat bila ``demo``."""
    baris = "".join(
        f'<tr><td><a href="{escape(c.berkas)}">{escape(c.laporan.judul or c.laporan.sumber)}</a>'
        f'<span class="meta sumber">{escape(c.laporan.sumber)}</span></td>'
        f'<td class="num">{c.laporan.profil.tingkat}/5</td>'
        f'<td class="num">{len(c.laporan.kalimat)}</td>'
        f'<td class="num">{len(c.laporan.temuan)}</td>'
        f"<td>{', '.join(sorted({t.kode for t in c.laporan.temuan})) or '–'}</td></tr>"
        for c in sorted(contoh, key=lambda c: (-c.laporan.profil.tingkat, c.berkas))
    )
    tabel = (
        '<table><thead><tr><th scope="col">Teks</th><th scope="col">Tingkat</th><th scope="col">Kalimat</th>'
        f'<th scope="col">Temuan</th><th scope="col">Aturan yang terpicu</th></tr></thead><tbody>{baris}</tbody></table>'
    )
    if not demo:
        isi = f"""
<h1>Rekap pemeriksaan struktur argumen</h1>
<p class="lead">{len(contoh)} teks diperiksa, diurutkan dari tingkat struktur tertinggi. Buka judul teks untuk melihat label peran per kalimat dan rincian temuannya.</p>
{tabel}"""
        return _halaman(
            "Rekap pemeriksaan · nalar-kritis-lint",
            isi,
            deskripsi="Rekap pemeriksaan struktur argumen",
        )
    pengguna = "".join(
        f'<tr><th scope="row">{escape(siapa)}</th><td>{escape(untuk)}</td><td><code>{escape(perintah)}</code></td></tr>'
        for siapa, untuk, perintah in PENGGUNA
    )
    isi = f"""
<h1>Pemeriksa struktur argumen teks berbahasa Indonesia berdasarkan Model Toulmin</h1>
<p class="lead">nalar-kritis-lint membaca teks argumentasi, memberi label peran Toulmin pada setiap kalimat (klaim, data, jaminan, dukungan, kualifikasi, sanggahan), lalu memberi umpan balik formatif tentang struktur, bukti, dan pola sesat pikir. Program berjalan di komputer pengguna tanpa model bahasa daring.</p>
<h2>Teks contoh</h2>
{tabel}
<p class="anjuran catatan">Teks contoh ditulis untuk demonstrasi; nama sekolah, survei, dan angka di dalamnya rekaan.</p>
<h2>Pengguna dan cara pakai</h2>
<table class="pengguna"><thead><tr><th scope="col">Pengguna</th><th scope="col">Keperluan</th><th scope="col">Perintah</th></tr></thead><tbody>{pengguna}</tbody></table>
<h2>Menjalankan di komputer sendiri</h2>
<pre><code>uv tool install git+{URL_REPO}
nalar periksa esai.md</code></pre>"""
    return _halaman(
        "nalar-kritis-lint: pemeriksa struktur argumen",
        isi,
        deskripsi="Pemeriksa struktur argumen teks berbahasa Indonesia berdasarkan Model Toulmin",
    )


def bangun_situs(
    contoh: Sequence[HalamanContoh], tujuan: Path, *, demo: bool = False
) -> list[Path]:
    """Tulis seluruh halaman situs ke folder tujuan dan kembalikan daftar berkasnya."""
    tujuan.mkdir(parents=True, exist_ok=True)
    tertulis: list[Path] = []
    for berkas, isi in (
        ("index.html", indeks_html(contoh, demo=demo)),
        ("aturan.html", aturan_html()),
        *((c.berkas, laporan_html(c.laporan)) for c in contoh),
    ):
        jalur = tujuan / berkas
        jalur.write_text(isi, encoding="utf-8")
        tertulis.append(jalur)
    (tujuan / ".nojekyll").write_text("", encoding="utf-8")
    return tertulis
