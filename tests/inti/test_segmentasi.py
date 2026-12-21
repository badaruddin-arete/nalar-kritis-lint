from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from nalar_kritis.inti.segmentasi import PetaBaris, normalkan, samarkan_markdown, segmentasi


def _kalimat(teks: str) -> list[str]:
    return [s.teks for s in segmentasi(teks).segmen]


def test_kalimat_dipisah_pada_tanda_akhir_diikuti_huruf_kapital() -> None:
    assert _kalimat("Sekolah perlu berubah. Siswa setuju! Apakah guru setuju? Ya.") == [
        "Sekolah perlu berubah.",
        "Siswa setuju!",
        "Apakah guru setuju?",
        "Ya.",
    ]


def test_singkatan_gelar_dan_inisial_tidak_memutus_kalimat() -> None:
    teks = "Menurut Prof. Ani dan Dr. Budi, M. Yusuf benar (hlm. 12). Kalimat kedua."
    assert _kalimat(teks) == [
        "Menurut Prof. Ani dan Dr. Budi, M. Yusuf benar (hlm. 12).",
        "Kalimat kedua.",
    ]


def test_dll_di_akhir_kalimat_tetap_memutus() -> None:
    assert _kalimat("Ada buku, pena, dll. Semua dibawa.") == [
        "Ada buku, pena, dll.",
        "Semua dibawa.",
    ]


def test_angka_desimal_dan_ribuan_tidak_memutus() -> None:
    assert _kalimat("Ada 1.200 siswa dan 3.5 persen. Itu banyak.") == [
        "Ada 1.200 siswa dan 3.5 persen.",
        "Itu banyak.",
    ]


def test_huruf_kecil_sesudah_titik_tidak_memutus() -> None:
    assert _kalimat("Ini contoh dsb. dan seterusnya.") == ["Ini contoh dsb. dan seterusnya."]


def test_kutipan_penutup_ikut_kalimat() -> None:
    assert _kalimat('Ia berkata, "Ini benar." Lalu pergi.') == [
        'Ia berkata, "Ini benar."',
        "Lalu pergi.",
    ]


def test_paragraf_dipisah_baris_kosong() -> None:
    hasil = segmentasi("Satu. Dua.\n\n  \nTiga.\n")
    assert [s.paragraf for s in hasil.segmen] == [0, 0, 1]
    assert len(hasil.paragraf) == 2


def test_judul_markdown_diambil_dan_tidak_menjadi_kalimat() -> None:
    hasil = segmentasi("# Judul Esai\n\nIsi **tebal** dan `kode` serta [tautan](https://x.id).\n")
    assert hasil.judul == "Judul Esai"
    assert [s.teks for s in hasil.segmen] == ["Isi tebal dan kode serta tautan."]


def test_blok_kode_komentar_dan_front_matter_dibuang() -> None:
    teks = "---\njudul: x\n---\n\nAwal.\n\n```\nKode. Tidak.\n```\n\n<!-- Catatan. -->\nAkhir.\n"
    assert _kalimat(teks) == ["Awal.", "Akhir."]


def test_butir_daftar_menjadi_satuan_sendiri() -> None:
    teks = "Alasan:\n- Pertama, fokus menurun\n- Kedua, biaya naik\n1. Ketiga\n"
    assert _kalimat(teks) == ["Alasan:", "Pertama, fokus menurun", "Kedua, biaya naik", "Ketiga"]


def test_kutipan_blok_dibersihkan() -> None:
    assert _kalimat("> Namun, ada yang menolak.\n> Mereka keliru.") == [
        "Namun, ada yang menolak.",
        "Mereka keliru.",
    ]


def test_teks_kosong_atau_tanda_baca_saja() -> None:
    assert segmentasi("").segmen == ()
    assert segmentasi("...\n\n!!!").segmen == ()


def test_judul_tingkat_dua_tidak_menjadi_judul() -> None:
    assert segmentasi("## Sub\n\nIsi.").judul is None


def test_samarkan_menjaga_panjang() -> None:
    teks = "# J\n**a** _b_ [c](d)\n> e"
    tersamar, judul = samarkan_markdown(teks)
    assert len(tersamar) == len(teks)
    assert judul == "J"


def test_peta_baris_kolom() -> None:
    peta = PetaBaris("ab\ncd\n\nef")
    assert peta.posisi(0).model_dump() == {"baris": 1, "kolom": 1}
    assert peta.posisi(4).model_dump() == {"baris": 2, "kolom": 2}
    assert peta.posisi(7).model_dump() == {"baris": 4, "kolom": 1}


_HURUF = st.sampled_from(list("abcAB Z9.,!?\n\n\"'()#*-_>[]`:…ÉéА"))


@given(st.text(alphabet=_HURUF, max_size=400))
def test_properti_rentang_selalu_menunjuk_teks_asli(teks: str) -> None:
    hasil = segmentasi(teks)
    assert len(hasil.tersamar) == len(teks)
    akhir_sebelum = 0
    for seg in hasil.segmen:
        r = seg.rentang
        assert 0 <= r.awal < r.akhir <= len(teks)
        assert r.awal >= akhir_sebelum
        akhir_sebelum = r.akhir
        assert seg.teks == normalkan(hasil.tersamar[r.awal : r.akhir])
        assert seg.teks == seg.teks.strip()
        assert any(c.isalnum() for c in seg.teks)
    for seg in hasil.segmen:
        p = hasil.paragraf[seg.paragraf]
        assert p.awal <= seg.rentang.awal
        assert seg.rentang.akhir <= p.akhir


@given(st.text(alphabet=st.sampled_from(list("ab\n")), max_size=200), st.data())
def test_properti_peta_baris_setara_hitungan_naif(teks: str, data: st.DataObject) -> None:
    offset = data.draw(st.integers(min_value=0, max_value=len(teks)))
    posisi = PetaBaris(teks).posisi(offset)
    sebelum = teks[:offset]
    assert posisi.baris == sebelum.count("\n") + 1
    assert posisi.kolom == offset - (sebelum.rfind("\n") + 1) + 1
