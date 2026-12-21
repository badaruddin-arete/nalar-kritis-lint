# nalar-kritis-lint

[![CI](https://github.com/badaruddin-arete/nalar-kritis-lint/actions/workflows/ci.yml/badge.svg)](https://github.com/badaruddin-arete/nalar-kritis-lint/actions/workflows/ci.yml)
[![Pages](https://github.com/badaruddin-arete/nalar-kritis-lint/actions/workflows/pages.yml/badge.svg)](https://github.com/badaruddin-arete/nalar-kritis-lint/actions/workflows/pages.yml)
[![codecov](https://codecov.io/gh/badaruddin-arete/nalar-kritis-lint/graph/badge.svg)](https://codecov.io/gh/badaruddin-arete/nalar-kritis-lint)
[![Kode: Apache-2.0](https://img.shields.io/badge/kode-Apache--2.0-blue.svg)](LICENSE)
[![Konten: CC BY 4.0](https://img.shields.io/badge/konten-CC%20BY%204.0-lightgrey.svg)](LICENSE-CONTENT)
[![Python 3.13](https://img.shields.io/badge/Python-3.13-3776AB.svg?logo=python&logoColor=white)](pyproject.toml)
[![Notion: pelacak riset](https://img.shields.io/badge/Notion-pelacak%20riset-000000?logo=notion&logoColor=white)](https://salt-pisces-192.notion.site/43b95901f67181d18ca2d1c6b3ef21a7)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25496166.svg)](https://doi.org/10.5281/zenodo.25496166)

Pemeriksa struktur argumen teks berbahasa Indonesia berdasarkan Model Toulmin. Setiap kalimat diberi label klaim, data, jaminan, dukungan, kualifikasi, atau sanggahan, lalu lima belas aturan menunjuk bagian yang perlu direvisi beserta sarannya.

> [!IMPORTANT]
> Laporan `nalar-kritis-lint` adalah **umpan balik formatif untuk revisi, bukan nilai**. Pengenal peran membaca penanda wacana di permukaan teks, sehingga hubungan yang tersirat dapat terlewat. Tingkat struktur menggambarkan bentuk argumen, bukan kebenaran isinya. Guru tetap pemutus akhir.

![Laporan beranotasi untuk teks contoh literasi digital](docs/contoh-laporan.png)

## Pengguna

| Pengguna | Keperluan | Perintah |
| --- | --- | --- |
| Siswa SMA/SMK dan mahasiswa | Memeriksa draf esai argumentasi sebelum dikumpulkan dan melihat kalimat mana yang belum didukung data | `nalar periksa esai.md --anotasi` |
| Guru Bahasa Indonesia dan dosen pembimbing penulisan | Menyusun rekap satu kelas: tingkat struktur tiap teks dan laporan beranotasi per siswa, tanpa mengunggah tulisan ke layanan daring | `nalar situs tugas/ --keluaran rekap-kelas` |
| Pengelola kelas berbasis GitHub | Menampilkan temuan sebagai anotasi baris pada *pull request* lewat GitHub code scanning | `nalar periksa tugas/ --format sarif --keluaran hasil.sarif` |

Alat ini memeriksa bentuk argumen. Kebenaran isi, ejaan, plagiarisme, dan tulisan buatan AI berada di luar cakupannya.

## Ringkasan

`nalar` membaca berkas `.md` atau `.txt`, lalu bekerja dalam tiga langkah:

1. **Mengenali peran Toulmin per kalimat.** Leksikon 219 penanda wacana berbobot (*menurut saya*, *misalnya*, *hal ini berarti*, *sesuai dengan*, *kemungkinan besar*, *ada yang berpendapat*, *namun*) memberi skor pada setiap peran. Setiap label menyimpan frasa yang memicunya, sehingga siswa dapat melihat mengapa kalimatnya dibaca sebagai klaim atau data.
2. **Memeriksa lima belas aturan.** Struktur (tesis, sanggahan, simpulan), bukti (klaim tanpa data, sumber kabur), nalar (generalisasi mutlak, penalaran melingkar, empat pola sesat pikir), dan kejelasan (kalimat terlalu panjang).
3. **Menyusun profil.** Jumlah setiap unsur, kompleksitas argumen, dan tingkat struktur 0 sampai 5 yang diadaptasi dari Osborne, Erduran, dan Simon (2004).

Laporan tersedia untuk terminal, JSON, Markdown, SARIF 2.1.0 untuk GitHub code scanning, dan HTML beranotasi. Program berjalan sepenuhnya di komputer pengguna tanpa model daring.

| Komponen | Isi |
| --- | --- |
| `src/nalar_kritis/inti` | Inti murni tanpa I/O: segmentasi dengan offset asli, leksikon, pengenal peran, aturan, profil, evaluasi |
| `src/nalar_kritis/adapter` | CLI Typer, pembaca berkas, penyaji teks, JSON, Markdown, SARIF, dan HTML |
| `src/nalar_kritis/leksikon/penanda.toml` | Leksikon penanda wacana bahasa Indonesia, divalidasi Pydantic, dapat diganti |
| `data/contoh/` | Tiga teks argumentasi rekaan dengan kualitas berbeda |
| `data/korpus/` | Tujuh teks (65 kalimat) beranotasi peran untuk evaluasi |
| `tests/` | 148 uji unit dan uji properti Hypothesis |

## Masalah

Kajian berbasis Model Toulmin berulang kali menemukan kelemahan struktur pada teks argumentasi siswa: klaim tanpa data, data yang tidak dihubungkan ke klaim, atau pandangan lain yang tidak disinggung. Kajian pada 452 esai siswa sekolah menengah menemukan bahwa dukungan dan kualifikasi jarang muncul (Turós dkk., 2025), dan kajian pada mahasiswa Indonesia mencatat kesulitan yang sama dalam mencari dukungan dan menyusun kontra-argumen (Sundari & Febriyanti, 2021).

Umpan balik tentang struktur membutuhkan waktu karena guru harus menunjuk kalimat demi kalimat. `nalar-kritis-lint` mengerjakan penunjukan itu dan menjelaskan alasannya, sehingga waktu guru dapat dipakai untuk membahas isi.

## Model Toulmin

```mermaid
flowchart LR
    D["Data<br/><i>58% siswa membuka<br/>media sosial di kelas</i>"] --> Q{"Kualifikasi<br/><i>kemungkinan besar</i>"}
    Q --> K["Klaim<br/><i>Ponsel sebaiknya diatur,<br/>bukan dilarang</i>"]
    J["Jaminan<br/><i>Masalahnya cara pakai,<br/>bukan keberadaan ponsel</i>"] -.-> Q
    B["Dukungan<br/><i>Pasal 12 tata tertib</i>"] -.-> J
    S["Sanggahan<br/><i>Larangan lebih mudah ditegakkan;<br/>namun masalah pindah ke luar kelas</i>"] -.-> K
```

Contoh di atas diambil dari [`data/contoh/ponsel-di-kelas.md`](data/contoh/ponsel-di-kelas.md). Sanggahan dicatat dengan arahnya: `kontra` untuk pandangan lawan dan `bantahan` untuk jawabannya, karena tingkat struktur naik hanya bila pandangan lawan benar-benar dijawab.

## Mulai cepat

Membutuhkan [uv](https://docs.astral.sh/uv/) dan Python 3.13.

```bash
git clone https://github.com/badaruddin-arete/nalar-kritis-lint.git
cd nalar-kritis-lint
uv sync
uv run nalar periksa data/contoh/literasi-digital.md
```

Keluaran:

```text
data/contoh/literasi-digital.md
   5:38  peringatan  NK113  Alasan ini hampir sama isinya dengan klaim 'Literasi digital penting
                            bagi siswa'.
                            Ganti kalimat ini dengan data, contoh, atau penjelasan yang membawa
                            informasi baru.
    7:1  peringatan  NK106  Pandangan berlawanan pada kalimat ini tidak dijawab di paragraf yang
                            sama.
                            Setelah kalimat ini, tambahkan bantahan yang menunjukkan kelemahan
                            atau batas pandangan tersebut.
   ...
  profil Toulmin: klaim 4 · data 2 · jaminan 1 · dukungan 0 · kualifikasi 0 · sanggahan 1
  tingkat struktur: 3/5 Ada sanggahan, tetapi pandangan berlawanan belum dijawab dengan jelas.

1 teks diperiksa: 0 galat, 3 peringatan, 2 saran
```

Laporan beranotasi ketiga teks contoh terbit di [GitHub Pages](https://badaruddin-arete.github.io/nalar-kritis-lint/).

Perintah lain:

```bash
# Label peran setiap kalimat di terminal
uv run nalar periksa esai.md --anotasi

# Satu folder tugas sebagai SARIF untuk GitHub code scanning
uv run nalar periksa tugas/ --format sarif --keluaran hasil.sarif

# Laporan HTML beranotasi untuk dibagikan
uv run nalar periksa esai.md --format html --keluaran esai.html

# Rekap satu kelas: beranda berisi tingkat tiap teks dan satu halaman per teks
uv run nalar situs tugas/ --keluaran rekap-kelas

# Penjelasan dan dasar ilmiah satu aturan
uv run nalar jelaskan NK105

# Ketepatan pengenal peran pada korpus uji
uv run nalar evaluasi data/korpus/uji
```

`nalar periksa` keluar dengan kode 1 bila ada temuan pada atau di atas ambang `--gagal-pada` (`galat`, `peringatan`, `saran`, atau `tidak-pernah`; bawaan `galat`), dan kode 2 untuk berkas yang tidak ada atau leksikon yang tidak sah. Aturan dapat dimatikan dengan `--abaikan NK114`, dan leksikon dapat diganti dengan `--leksikon leksikon-saya.toml`.

## Arsitektur

Inti (`inti`) adalah fungsi murni: menerima teks, mengembalikan laporan Pydantic yang beku. Ruff menolak impor Typer, Rich, atau lapisan adaptor dari dalam inti. Markdown disamarkan dengan spasi sepanjang aslinya, sehingga baris dan kolom setiap temuan menunjuk berkas asli dan dapat disorot oleh editor maupun GitHub code scanning. Alur data, model, dan keputusan rancangan ada di [docs/ARSITEKTUR.md](docs/ARSITEKTUR.md).

### Dokumentasi riset dan catatan desain

| Dokumen | Isi |
| --- | --- |
| [docs/METODOLOGI.md](docs/METODOLOGI.md) | Model Toulmin, alur pengenalan peran, aturan, tingkat struktur, hasil evaluasi, batas pemakaian |
| [docs/ARSITEKTUR.md](docs/ARSITEKTUR.md) | Alur data, model data, keputusan rancangan, format keluaran, skema masukan |
| [Halaman aturan](https://badaruddin-arete.github.io/nalar-kritis-lint/aturan.html) | Lima belas aturan dengan penjelasan, saran, dan rujukan |
| [Halaman pelacak Notion](https://salt-pisces-192.notion.site/43b95901f67181d18ca2d1c6b3ef21a7) | Konteks masalah, matriks literatur, arsitektur, keamanan, dan hasil pengujian |

## Landasan ilmiah

| Rujukan | Temuan yang dipakai |
| --- | --- |
| Toulmin (2003), [10.1017/CBO9780511840005](https://doi.org/10.1017/CBO9780511840005) | Enam unsur argumen yang menjadi label kalimat |
| Stab & Gurevych (2017), [10.1162/coli_a_00295](https://doi.org/10.1162/coli_a_00295) | Pengenalan komponen argumen (klaim dan premis) pada esai persuasif, dengan penanda wacana dan posisi kalimat di antara cirinya |
| Lawrence & Reed (2019), [10.1162/coli_a_00364](https://doi.org/10.1162/coli_a_00364) | Tinjauan teknik penambangan argumen, termasuk peran dan batas penanda wacana |
| Chuang & Yan (2022), [10.1016/j.jslw.2022.100892](https://doi.org/10.1016/j.jslw.2022.100892) | Ko-okurensi unsur, bukan kehadiran tunggal, yang membedakan tingkat kecakapan menulis |
| Turós dkk. (2025), [10.3390/educsci15091226](https://doi.org/10.3390/educsci15091226) | Dukungan dan kualifikasi jarang muncul pada esai siswa |
| Sundari & Febriyanti (2021), [10.30998/scope.v5i2.8544](https://doi.org/10.30998/scope.v5i2.8544) | Kesulitan penulis Indonesia dalam mencari dukungan dan menyusun kontra-argumen |
| Osborne, Erduran & Simon (2004), [10.1002/tea.20035](https://doi.org/10.1002/tea.20035) | Lima tingkat kualitas argumentasi yang diadaptasi menjadi tingkat struktur |

## Pengujian

```bash
uv run ruff check src tests
uv run ruff format --check src tests
uv run mypy --strict src tests
uv run pytest --cov=nalar_kritis
uv run nalar evaluasi data/korpus/uji
```

| Pemeriksaan | Hasil |
| --- | --- |
| Uji unit dan uji properti | 148 lulus |
| Cakupan keseluruhan | 99% |
| Ruff dan mypy `--strict` dengan plugin Pydantic | bersih |
| Korpus uji, 26 kalimat | akurasi 0,85 · makro-F1 0,89 |

Uji properti Hypothesis memeriksa bahwa rentang setiap kalimat dan temuan selalu berada di dalam teks asli, bahwa konversi offset ke baris dan kolom setara dengan hitungan naif, dan bahwa penentuan peran tidak pernah melanggar invariannya, termasuk pada teks acak berisi Markdown dan huruf non-Latin. Korpus uji ditulis sesudah leksikon dibekukan. Kelemahan terbesar ada pada kalimat data tanpa penanda (perolehan 0,50); rinciannya di [docs/METODOLOGI.md](docs/METODOLOGI.md#hasil-evaluasi). CI menjalankan seluruh pemeriksaan di Ubuntu, Windows, dan macOS, dengan gerbang cakupan inti minimal 85%.

## Keamanan dan privasi

Program tidak mengirim data ke jaringan dan tidak memanggil model bahasa daring. Laporan HTML meng-*escape* seluruh teks masukan, tidak memuat skrip atau sumber luar, dan memasang CSP `default-src 'none'`. Berkas di atas 2 MB atau bukan UTF-8 ditolak. Tulisan siswa yang nyata adalah data pribadi; folder kerja `tugas/` dan `rekap-kelas/` sudah diabaikan Git agar tidak ikut terunggah. Model ancaman lengkap ada di [SECURITY.md](SECURITY.md).

Teks contoh dan korpus ditulis untuk repositori ini; nama sekolah, survei, dan angka di dalamnya rekaan.

## Batasan Teknis v1.0 & Peta Jalan v1.1

**Batasan v1.0**

- Peran dikenali per kalimat dari penanda wacana. Kalimat fakta atau klaim tanpa penanda dapat terbaca sebagai kalimat non-argumentatif.
- Satu kalimat mendapat satu peran utama; kalimat majemuk yang memuat klaim dan alasannya sekaligus dicatat dengan peran tambahan, bukan dipecah menjadi klausa.
- Aturan sesat pikir mengenali pola kalimat, bukan konteks. Kutipan yang sengaja menampilkan sesat pikir untuk dibantah tetap ditandai.
- Korpus evaluasi kecil dan dianotasi oleh penyusun leksikon.
- Leksikon disusun untuk bahasa Indonesia baku tulis; ragam lisan, bahasa daerah, dan campur kode belum diuji.

**Peta jalan v1.1**

- Pemecahan kalimat majemuk menjadi klausa argumentatif pada konjungsi *karena*, *sehingga*, dan *meskipun*.
- Korpus anotasi dari tulisan siswa yang dianonimkan dengan dua anotator dan ukuran kesepakatan antaranotator.
- Komentar penanda di dalam berkas (`<!-- nalar: abaikan NK114 -->`) untuk mematikan aturan per paragraf.
- Leksikon tambahan untuk teks ilmiah populer dan esai mata pelajaran IPA.

## Sitasi

Metadata sitasi tersedia di [CITATION.cff](CITATION.cff) dan [codemeta.json](codemeta.json). Penulis: M. Badaruddin ([ORCID 0009-0003-4546-5522](https://orcid.org/0009-0003-4546-5522)).

DOI Zenodo untuk seluruh versi: [10.5281/zenodo.25496166](https://doi.org/10.5281/zenodo.25496166). DOI arsip versi 1.0.0: [10.5281/zenodo.25496167](https://doi.org/10.5281/zenodo.25496167). Tombol **Cite this repository** di GitHub memakai metadata yang sama.

## Lisensi

Repositori ini memakai lisensi ganda.

| Bagian | Lisensi | Berkas |
| --- | --- | --- |
| Kode sumber (`src/`, kecuali leksikon), `tests/`, konfigurasi proyek, alur kerja `.github/`, metadata sitasi | Apache-2.0 | [LICENSE](LICENSE), [NOTICE](NOTICE) |
| Dokumentasi (`README.md`, `docs/`), leksikon `penanda.toml`, teks contoh dan korpus (`data/`), diagram, dan materi non-kode lainnya | CC BY 4.0 | [LICENSE-CONTENT](LICENSE-CONTENT) |
| Dependensi pihak ketiga (Pydantic, Typer, Rich, dan lainnya) | Lisensi masing-masing | Tidak didistribusikan ulang di repositori ini |

Copyright 2026 M. Badaruddin.
