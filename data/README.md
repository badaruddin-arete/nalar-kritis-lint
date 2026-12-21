# Data

Semua data di folder ini ditulis untuk repositori ini dan dilisensikan di bawah CC BY 4.0 (lihat `LICENSE-CONTENT`). Tidak ada tulisan siswa yang nyata.

## Teks contoh (`contoh/`)

Tiga teks argumentasi pendek untuk demonstrasi, sengaja dibuat berbeda kualitasnya. Nama sekolah, survei, pasal tata tertib, dan angka di dalamnya rekaan.

| Berkas | Tujuan | Tingkat | Aturan yang terpicu |
| --- | --- | ---: | --- |
| `contoh/ponsel-di-kelas.md` | Argumen lengkap: klaim, data, jaminan, dukungan, kualifikasi, dua sanggahan yang dibantah | 5 | tidak ada |
| `contoh/literasi-digital.md` | Argumen sedang: penalaran melingkar, kontra tanpa bantahan, serangan pribadi, kalimat panjang | 3 | NK103, NK106, NK112, NK113, NK114 |
| `contoh/pekerjaan-rumah.md` | Argumen lemah: generalisasi mutlak, sumber kabur, empat pola sesat pikir, tanpa sanggahan | 2 | NK103, NK104, NK105, NK107 sampai NK111, NK115 |

Laporan beranotasi ketiga teks terbit di [GitHub Pages](https://badaruddin-arete.github.io/nalar-kritis-lint/).

## Korpus anotasi peran Toulmin (`korpus/`)

Tujuh teks argumentasi pendek (65 kalimat). Setiap kalimat diberi satu peran utama oleh penyusun: `klaim`, `data`, `jaminan`, `dukungan`, `kualifikasi`, `sanggahan`, atau `lain`. Nama sekolah dan angka di dalamnya rekaan.

| Bagian | Teks | Kalimat | Kegunaan |
| --- | ---: | ---: | --- |
| `korpus/pengembangan/` | 4 | 39 | Dipakai saat menyusun leksikon. Satu perbaikan leksikon (penanda metode pengumpulan data seperti *wawancara* dan *angket*, serta *diperlukan*) dibuat setelah melihat kesalahan di bagian ini. |
| `korpus/uji/` | 3 | 26 | Ditulis dan dianotasi sesudah leksikon dibekukan, lalu dipakai hanya untuk mengukur. |

Format setiap berkas:

```json
{
  "id": "kantin-sehat",
  "judul": "Kantin Sehat Dimulai dari Daftar Menu",
  "paragraf": [
    [ { "teks": "Kantin sekolah perlu membatasi minuman manis.", "peran": "klaim" } ]
  ]
}
```

Jalankan evaluasi dengan `uv run nalar evaluasi data/korpus/uji`. Hasil dan keterbatasannya dibahas di [docs/METODOLOGI.md](../docs/METODOLOGI.md#hasil-evaluasi).
