# Arsitektur

`nalar-kritis-lint` dibagi menjadi dua lapisan. Inti (`src/nalar_kritis/inti`) adalah fungsi murni tanpa I/O: menerima teks, mengembalikan laporan. Adaptor (`src/nalar_kritis/adapter`) membaca berkas, menjalankan CLI Typer, dan menyajikan laporan. Batas itu dijaga oleh Ruff: inti tidak boleh mengimpor Typer, Rich, atau modul adaptor.

## Alur data

```mermaid
flowchart LR
    subgraph Adaptor
        B["berkas.py<br/>UTF-8, BOM, CRLF,<br/>batas ukuran"]
        C["cli.py<br/>Typer"]
        O["keluaran.py · html.py<br/>teks, JSON, Markdown,<br/>SARIF 2.1.0, HTML"]
    end
    subgraph Inti["Inti murni"]
        S["segmentasi.py<br/>paragraf, kalimat,<br/>offset asli"]
        L[("penanda.toml<br/>divalidasi Pydantic")]
        P["peran.py<br/>skor penanda<br/>per kalimat"]
        A["analisis.py<br/>kalimat topik, tesis"]
        R["aturan.py<br/>NK101–NK115"]
        F["profil.py<br/>jumlah unsur,<br/>kompleksitas, tingkat"]
    end
    C --> B --> S --> P --> A
    L --> P
    L --> R
    A --> R --> F
    F --> O
    A --> O
```

## Model data

Seluruh model adalah Pydantic v2 beku dengan `extra="forbid"`. Laporan yang sama selalu menghasilkan JSON yang sama, dan medan yang salah ketik di leksikon atau korpus ditolak dengan pesan yang menunjuk lokasinya.

```mermaid
classDiagram
    direction LR
    class Laporan {
        sumber: str
        judul: str | None
        tesis: int | None
        versi: str
    }
    class Paragraf {
        indeks: int
        rentang: Rentang
    }
    class Kalimat {
        indeks: int
        teks: str
        rentang: Rentang
        peran: Peran
        peran_tambahan: tuple~Peran~
        arah: ArahSanggahan | None
        keyakinan: float
        alasan: str
    }
    class Penanda {
        peran: Peran
        frasa: str
        rentang: Rentang
        bobot: float
    }
    class Temuan {
        kode: str
        keparahan: Keparahan
        kategori: Kategori
        pesan: str
        saran: str
        mulai: Posisi
        selesai: Posisi
    }
    class ProfilToulmin {
        jumlah: dict~Peran, int~
        kompleksitas: float
        tingkat: int
        sanggahan_kontra: int
        sanggahan_dibantah: int
    }
    Laporan "1" *-- "*" Paragraf
    Paragraf "1" *-- "*" Kalimat
    Kalimat "1" *-- "*" Penanda
    Laporan "1" *-- "*" Temuan
    Laporan "1" *-- "1" ProfilToulmin
```

## Keputusan rancangan

**Offset asli, bukan teks yang dibersihkan.** Markdown disamarkan dengan spasi yang panjangnya sama, bukan dihapus. Akibatnya setiap `Rentang` dan setiap `Posisi` (baris, kolom dalam titik kode) menunjuk berkas asli. SARIF menyatakan hal ini dengan `columnKind: "unicodeCodePoints"`, sehingga GitHub code scanning dan editor menyorot kata yang tepat. Properti ini diuji dengan Hypothesis pada teks acak yang berisi tanda baca, Markdown, dan huruf non-Latin.

**Leksikon sebagai data.** Penanda wacana tidak ditulis di kode. Berkas TOML divalidasi skema Pydantic: bobot harus di antara 0 dan 3, arah hanya boleh untuk sanggahan, setiap pola harus dapat dikompilasi, dan kode aturan sesat pikir harus dikenal. Guru dapat menyalin leksikon bawaan, menambah penanda khas mata pelajarannya, lalu memakainya dengan `--leksikon`.

**Aturan dapat dijelaskan.** Setiap kalimat menyimpan penanda yang memicunya dan alasan dalam kalimat biasa. Laporan HTML menampilkan alasan itu saat penunjuk diarahkan ke kalimat, dan `nalar jelaskan KODE` menampilkan dasar ilmiah setiap aturan.

**Kode keluar seperti linter.** `nalar periksa` keluar dengan kode 1 bila ada temuan pada atau di atas ambang `--gagal-pada` (bawaan `galat`), dan kode 2 untuk berkas yang tidak ada, leksikon yang tidak sah, atau kode aturan yang salah ketik. Dengan begitu perintah ini dapat dipasang di alur kerja CI repositori tugas.

## Format keluaran

| Format | Opsi | Pemakaian |
| --- | --- | --- |
| Teks | `--format teks` (bawaan), `--anotasi` | Terminal, dengan baris:kolom seperti linter umum |
| JSON | `--format json` | Analisis lanjutan; memuat setiap kalimat, penanda, dan temuan |
| Markdown | `--format markdown` | Ditempel ke catatan guru atau komentar tugas |
| SARIF 2.1.0 | `--format sarif` | GitHub code scanning dan penampil SARIF di editor |
| HTML | `--format html` | Satu teks beranotasi, tanpa skrip dan sumber luar |

Situs GitHub Pages dibangun oleh `nalar situs data/contoh --demo` dari teks contoh yang sama setiap kali `main` berubah. Tanpa `--demo`, perintah yang sama menghasilkan rekap kelas untuk folder tugas. Nama halaman diambil dari jalur relatif (`kelas-a/andi.md` menjadi `kelas-a--andi.html`) agar berkas bernama sama di subfolder berbeda tidak saling menimpa.

## Skema masukan

| Masukan | Format | Validasi |
| --- | --- | --- |
| Teks | `.md`, `.markdown`, `.txt`, atau stdin (`-`) | UTF-8 dengan atau tanpa BOM, maksimal 2.000.000 bita; folder ditelusuri rekursif |
| Leksikon | TOML: `versi`, `penanda[]`, `mutlak`, `sumber_kabur`, `sesat_pikir[]`, `kata_henti` | Skema Pydantic `Leksikon` |
| Korpus | JSON: `id`, `judul`, `paragraf[][]` berisi `teks` dan `peran` | Skema Pydantic `TeksEmas`; segmentasi harus menghasilkan kalimat yang sama |

## Pengujian per lapisan

| Lapisan | Isi |
| --- | --- |
| `tests/inti` | Segmentasi (singkatan, Markdown, daftar, kutipan), leksikon tidak sah, peran per kalimat, setiap aturan positif dan negatif, tingkat 0 sampai 5, regresi teks contoh, penjaga angka evaluasi |
| `tests/adapter` | Pembacaan berkas, struktur SARIF, JSON yang dapat diurai ulang, escape HTML terhadap masukan berisi skrip, seluruh perintah CLI dan kode keluarnya |
| Uji properti | Rentang kalimat dan temuan selalu berada di dalam teks, konversi offset ke baris dan kolom setara dengan hitungan naif, penentuan peran tidak pernah melanggar invarian |

CI menjalankan Ruff, `mypy --strict` dengan plugin Pydantic, seluruh uji dengan profil Hypothesis 300 contoh, gerbang cakupan inti 85 persen, uji asap pada teks contoh, dan evaluasi korpus uji di Ubuntu, Windows, dan macOS.
