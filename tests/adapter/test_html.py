from __future__ import annotations

import re
from typing import TYPE_CHECKING

from nalar_kritis import periksa
from nalar_kritis.adapter.html import (
    HalamanContoh,
    aturan_html,
    bangun_situs,
    indeks_html,
    laporan_html,
)
from nalar_kritis.inti.aturan import ATURAN

if TYPE_CHECKING:
    from pathlib import Path

JAHAT = "# <script>alert(1)</script>\n\nMenurut saya, <img src=x onerror=alert(1)> harus dilarang. Katanya begitu."


def test_laporan_html_meng_escape_masukan() -> None:
    html = laporan_html(periksa(JAHAT, sumber="<b>x</b>.md"))
    assert "<script>" not in html
    assert "<img" not in html
    assert "&lt;script&gt;" in html
    assert "&lt;b&gt;x&lt;/b&gt;.md" in html


def test_halaman_tanpa_skrip_dan_sumber_luar() -> None:
    for html in (laporan_html(periksa(JAHAT)), aturan_html(), indeks_html([])):
        assert "Content-Security-Policy" in html
        assert "<script" not in html
        assert not re.search(r"""\bsrc=["']https?:""", html)
        assert '<html lang="id">' in html


def test_laporan_html_menandai_tesis_dan_temuan() -> None:
    html = laporan_html(periksa("Menurut saya, semua sekolah harus libur.\n\nLangit biru."))
    assert 'class="k k-klaim tesis"' in html
    assert 'href="#t1"' in html
    assert 'href="aturan.html#NK107"' in html


def test_laporan_tanpa_temuan() -> None:
    teks = (
        "Menurut saya, sekolah perlu libur. Misalnya, siswa lelah. Artinya, istirahat penting. "
        "Ada yang berpendapat libur merugikan. Namun, pendapat itu keliru."
    )
    assert "Tidak ada temuan." in laporan_html(periksa(teks))


def test_katalog_aturan_lengkap() -> None:
    html = aturan_html()
    for kode in ATURAN:
        assert f'id="{kode}"' in html
    assert "https://doi.org/10.1002/tea.20035" in html
    assert "Heuristik pola bahasa" in html


def test_bangun_situs(tmp_path: Path) -> None:
    contoh = [HalamanContoh("a.html", periksa("Menurut saya, sekolah perlu libur.", sumber="a.md"))]
    tertulis = bangun_situs(contoh, tmp_path / "situs")
    nama = sorted(p.name for p in tertulis)
    assert nama == ["a.html", "aturan.html", "index.html"]
    assert (tmp_path / "situs" / ".nojekyll").exists()
    assert 'href="a.html"' in (tmp_path / "situs" / "index.html").read_text("utf-8")


def test_beberapa_temuan_pada_satu_kalimat_dipisah_koma() -> None:
    html = laporan_html(
        periksa("Semua orang tahu bahwa semua siswa pasti malas karena semua siswa malas.")
    )
    tanda = re.search(r'<sup class="tanda">(.*?)</sup>', html)
    assert tanda is not None
    assert '</a>,<a href="#t' in tanda.group(1)
    assert html.count('<sup class="tanda">') == 1


def test_legenda_memuat_kalimat_tanpa_peran() -> None:
    html = laporan_html(periksa("Menurut saya, sekolah perlu libur.\n\nLangit biru."))
    assert '<span class="t">Tanpa peran</span>' in html


def test_indeks_demo_dan_rekap() -> None:
    contoh = [HalamanContoh("a.html", periksa("Menurut saya, sekolah perlu libur.", sumber="a.md"))]
    demo = indeks_html(contoh, demo=True)
    rekap = indeks_html(contoh)
    assert "Pengguna dan cara pakai" in demo
    assert "rekaan" in demo
    assert "Rekap pemeriksaan struktur argumen" in rekap
    assert "rekaan" not in rekap
    assert "Pengguna dan cara pakai" not in rekap
    assert '<span class="meta sumber">a.md</span>' in rekap


def test_katalog_aturan_punya_daftar_ringkas() -> None:
    html = aturan_html()
    for kode in ATURAN:
        assert f'<a href="#{kode}">{kode}</a>' in html
