# Metodologi

Dokumen ini menjelaskan dasar ilmiah `nalar-kritis-lint`, cara pengenal peran bekerja, cara tingkat struktur dihitung, hasil evaluasinya, dan batas yang perlu diketahui guru sebelum memakai laporannya.

## Masalah yang dijawab

Kajian berbasis Model Toulmin berulang kali menemukan kelemahan struktur pada teks argumentasi siswa: klaim tanpa data, data yang tidak dihubungkan ke klaim, atau pandangan lain yang tidak disinggung sama sekali. Turós dkk. (2025) mengodekan 452 esai siswa sekolah menengah dengan enam unsur Toulmin dan menemukan bahwa klaim, data, dan sanggahan sering muncul, sedangkan dukungan (*backing*) dan pembatas (*qualifier*) jarang. Sundari dan Febriyanti (2021) mencatat kesulitan serupa pada mahasiswa Indonesia: memberi argumen, mencari dukungan, dan menyusun kontra-argumen adalah bagian yang paling berat.

Umpan balik tentang struktur membutuhkan waktu. Guru harus membaca ulang setiap paragraf untuk menunjuk kalimat mana yang menjadi klaim dan kalimat mana yang menopangnya. `nalar-kritis-lint` mengerjakan langkah penunjukan itu dan menyisakan penilaian kepada guru.

## Model Toulmin

Toulmin (2003) menguraikan argumen praktis menjadi enam unsur. Pengurai ini memakai keenamnya sebagai label kalimat.

| Unsur | Istilah asli | Pertanyaan yang dijawab | Contoh penanda |
| --- | --- | --- | --- |
| Klaim | *claim* | Apa yang ingin diterima pembaca? | *menurut saya*, *oleh karena itu*, *sebaiknya* |
| Data | *data, grounds* | Fakta apa yang mendasarinya? | *misalnya*, *survei*, *58 persen*, *karena* |
| Jaminan | *warrant* | Mengapa data itu mendukung klaim? | *hal ini berarti*, *jika ..., maka ...* |
| Dukungan | *backing* | Apa yang membuat jaminan itu berlaku? | *sesuai dengan*, *Pasal 12*, *Toulmin (2003)* |
| Kualifikasi | *qualifier* | Seberapa kuat klaim itu? | *kemungkinan besar*, *cenderung*, *sebagian besar* |
| Sanggahan | *rebuttal* | Kapan klaim tidak berlaku, dan bagaimana pandangan lain dijawab? | *ada yang berpendapat*, *namun*, *meskipun demikian* |

Dalam teks siswa, sanggahan memainkan dua fungsi yang berbeda: menghadirkan pandangan lawan dan menjawabnya. Pengurai mencatat fungsi itu sebagai `arah`: `kontra` untuk pandangan lawan, `bantahan` untuk jawabannya. Pembedaan ini diperlukan oleh aturan NK106 dan oleh tingkat struktur.

```mermaid
flowchart LR
    D["Data<br/><i>Survei 2025: 58% siswa<br/>membuka media sosial</i>"] --> Q{"Kualifikasi<br/><i>kemungkinan besar</i>"}
    Q --> K["Klaim<br/><i>Ponsel sebaiknya diatur,<br/>bukan dilarang</i>"]
    J["Jaminan<br/><i>Masalahnya cara pakai,<br/>bukan keberadaan ponsel</i>"] -.-> Q
    B["Dukungan<br/><i>Pasal 12 tata tertib</i>"] -.-> J
    S["Sanggahan<br/><i>Larangan lebih mudah ditegakkan;<br/>namun masalah pindah ke luar kelas</i>"] -.-> K
```

## Alur pengenalan peran

Pengenalan berjalan pada tingkat kalimat dan sepenuhnya berbasis aturan. Tidak ada model statistik dan tidak ada panggilan ke layanan daring, sehingga hasilnya sama di setiap komputer dan setiap label dapat ditelusuri ke frasa yang memicunya.

1. **Segmentasi.** Penanda Markdown (judul, daftar, penekanan, tautan, blok kode, komentar) diganti spasi dengan panjang yang sama. Teks lalu dipecah menjadi paragraf pada baris kosong dan menjadi kalimat pada `.`, `!`, `?`, atau `…` yang diikuti huruf kapital atau angka. Singkatan gelar dan rujukan (*Prof.*, *Dr.*, *hlm.*, *dkk.*, inisial nama) tidak memutus kalimat. Karena penyamaran menjaga panjang teks, setiap rentang kalimat menunjuk posisi yang tepat di berkas asli.
2. **Pencocokan penanda.** Leksikon `src/nalar_kritis/leksikon/penanda.toml` memuat 219 frasa dan pola penanda peran dalam 18 kelompok berbobot (0,8 sampai 2,0), ditambah 50 pola untuk aturan generalisasi mutlak, sumber kabur, dan sesat pikir. Sebagian kelompok hanya berlaku di awal kalimat: *karena* di awal kalimat adalah penanda data yang kuat, sedangkan *karena* di tengah kalimat hanya menambah data sebagai peran tambahan. Frasa yang bertumpang tindih diselesaikan dengan mendahulukan frasa terpanjang.
3. **Penentuan peran.** Skor setiap peran adalah jumlah bobot penandanya. Peran dengan skor tertinggi menjadi peran utama; seri diputus dengan urutan klaim, data, dukungan, jaminan, sanggahan. Peran lain dengan skor minimal 0,8 dicatat sebagai peran tambahan. Kalimat yang hanya memuat kualifikasi dibaca sebagai klaim berpagar. Keyakinan adalah porsi skor peran utama terhadap seluruh skor.
4. **Kalimat topik.** Kalimat pertama paragraf yang tidak memuat penanda, tetapi ditopang data, jaminan, atau dukungan di kalimat sesudahnya, dibaca sebagai klaim dengan keyakinan 0,35. Pola ini mengikuti kebiasaan paragraf argumentasi. Stab dan Gurevych (2017) juga memakai posisi kalimat, di samping penanda wacana, sebagai ciri untuk mengenali komponen argumen.
5. **Pendirian utama.** Pada teks dua paragraf atau lebih, tesis dicari di paragraf pembuka (klaim terakhir yang paling yakin), lalu di paragraf penutup bila pembuka tidak memuat klaim.

Tinjauan Lawrence dan Reed (2019) membahas penanda wacana sebagai salah satu ciri penambangan argumen sekaligus batasnya: tidak semua relasi argumentatif ditandai secara eksplisit. Batas itu tampak pada hasil evaluasi di bawah.

## Aturan pemeriksaan

Lima belas aturan dikelompokkan menjadi empat kategori. Daftar lengkap dengan penjelasan dan saran ada di halaman [aturan](https://badaruddin-arete.github.io/nalar-kritis-lint/aturan.html) dan dapat dibaca dari terminal dengan `nalar jelaskan KODE`.

| Kategori | Aturan | Dasar |
| --- | --- | --- |
| Struktur | NK101 tanpa klaim, NK102 tesis tidak tegas, NK105 tanpa sanggahan, NK106 kontra tidak dibantah, NK115 penutup tanpa simpulan | Toulmin (2003); Osborne dkk. (2004); Turós dkk. (2025) |
| Bukti | NK103 klaim tanpa data, NK104 data tanpa jaminan, NK108 sumber kabur | Toulmin (2003); Chuang dan Yan (2022); Sundari dan Febriyanti (2021) |
| Nalar | NK107 generalisasi mutlak, NK109 ad populum, NK110 dilema palsu, NK111 lereng licin, NK112 serangan pribadi, NK113 penalaran melingkar | NK107 dan NK113 dari unsur Toulmin; NK109 sampai NK112 heuristik pola bahasa |
| Kejelasan | NK114 kalimat lebih dari 40 kata | Heuristik keterbacaan |

Aturan sesat pikir NK109 sampai NK112 menandai pola permukaan yang sering menyertai sesat pikir, misalnya *semua orang juga setuju, jadi ...* atau *tidak perlu didengar*. Pola seperti itu tidak membuktikan bahwa penalaran penulis keliru, sehingga keparahannya selalu `saran`. NK113 membandingkan kata isi kalimat pendukung dengan klaim yang ditopangnya; kemiripan Jaccard 0,6 atau lebih dibaca sebagai alasan yang hanya mengulang klaim.

## Profil dan tingkat struktur

Chuang dan Yan (2022) menganalisis 150 esai ujian penempatan dan menemukan bahwa kehadiran satu unsur Toulmin tidak memprediksi tingkat kecakapan. Yang membedakan adalah ko-okurensi beberapa unsur. Karena itu profil memuat dua ukuran:

- **Jumlah per unsur**, dihitung dari peran utama dan peran tambahan.
- **Kompleksitas**, yaitu rerata banyaknya unsur berbeda pada paragraf yang memuat klaim.

Tingkat struktur 0 sampai 5 diadaptasi dari lima tingkat kualitas argumentasi Osborne, Erduran, dan Simon (2004), ditambah tingkat 0 untuk teks tanpa klaim.

```mermaid
flowchart TD
    A{"Ada klaim?"} -- tidak --> T0["Tingkat 0"]
    A -- ya --> B{"Ada data, jaminan,<br/>atau dukungan?"}
    B -- tidak --> T1["Tingkat 1<br/>klaim tanpa dasar"]
    B -- ya --> C{"Berapa pandangan lawan<br/>yang dibantah?"}
    C -- "dua atau lebih" --> T5["Tingkat 5"]
    C -- satu --> T4["Tingkat 4"]
    C -- nol --> D{"Ada kalimat<br/>sanggahan?"}
    D -- ya --> T3["Tingkat 3<br/>sanggahan lemah"]
    D -- tidak --> T2["Tingkat 2<br/>berdasar, tanpa sanggahan"]
```

Pandangan lawan dihitung dibantah bila kalimat `kontra` itu sendiri memuat penanda bantahan (*memang ..., tetapi ...*) atau diikuti kalimat `bantahan` di paragraf yang sama.

## Hasil evaluasi

Korpus di `data/korpus/` berisi tujuh teks pendek yang setiap kalimatnya diberi peran oleh penyusun. Bagian `pengembangan` dipakai saat menyusun leksikon; satu perbaikan leksikon dibuat setelah melihat kesalahan di bagian ini. Bagian `uji` ditulis dan dianotasi sesudah leksikon dibekukan. Evaluasi membandingkan peran utama hasil mesin dengan anotasi, dan dapat diulang dengan `uv run nalar evaluasi data/korpus/uji`.

| Bagian | Kalimat | Akurasi | Makro-F1 |
| --- | ---: | ---: | ---: |
| Pengembangan | 39 | 0,85 | 0,89 |
| Uji | 26 | 0,85 | 0,89 |

Rincian per peran pada bagian uji:

| Peran | Presisi | Perolehan | F1 | Kalimat |
| --- | ---: | ---: | ---: | ---: |
| Klaim | 0,88 | 1,00 | 0,93 | 7 |
| Data | 0,75 | 0,50 | 0,60 | 6 |
| Jaminan | 1,00 | 1,00 | 1,00 | 2 |
| Dukungan | 1,00 | 1,00 | 1,00 | 1 |
| Sanggahan | 1,00 | 0,83 | 0,91 | 6 |

Angka ini perlu dibaca dengan tiga catatan. Pertama, korpusnya kecil dan ditulis oleh penyusun yang sama dengan leksikonnya, sehingga angka di atas adalah batas atas yang optimistis, bukan ukuran kinerja pada esai siswa yang sebenarnya. Kedua, kelemahan terbesar ada pada data: kalimat fakta tanpa penanda, seperti *Sampah plastik dari kantin menumpuk setiap pekan*, terbaca sebagai kalimat non-argumentatif. Ketiga, kualifikasi tidak pernah menjadi peran utama dalam anotasi, sehingga tidak dinilai di tabel; unsur ini dicatat sebagai peran tambahan.

## Batas pemakaian

- Laporan adalah umpan balik formatif untuk revisi, bukan nilai. Tingkat struktur menggambarkan bentuk argumen, bukan kebenaran isinya. Teks yang strukturnya sempurna tetap bisa memuat data yang keliru.
- Pengenal peran membaca penanda permukaan. Penulis yang mahir sering menyiratkan hubungan tanpa penanda; teks seperti itu bisa mendapat temuan NK103 atau NK104 yang tidak adil. Guru tetap pemutus akhir.
- Leksikon disusun untuk bahasa Indonesia baku tulis. Ragam lisan, bahasa daerah, dan teks campur kode belum diuji.
- Aturan sesat pikir tidak memahami konteks. Kutipan yang sengaja menampilkan sesat pikir untuk dibantah tetap ditandai.

## Rujukan

- Chuang, P.-L., & Yan, X. (2022). An investigation of the relationship between argument structure and essay quality in assessed writing. *Journal of Second Language Writing*, 56, 100892. <https://doi.org/10.1016/j.jslw.2022.100892>
- Lawrence, J., & Reed, C. (2019). Argument Mining: A Survey. *Computational Linguistics*, 45(4), 765–818. <https://doi.org/10.1162/coli_a_00364>
- Osborne, J., Erduran, S., & Simon, S. (2004). Enhancing the quality of argumentation in school science. *Journal of Research in Science Teaching*, 41(10), 994–1020. <https://doi.org/10.1002/tea.20035>
- Stab, C., & Gurevych, I. (2017). Parsing Argumentation Structures in Persuasive Essays. *Computational Linguistics*, 43(3), 619–659. <https://doi.org/10.1162/coli_a_00295>
- Sundari, H., & Febriyanti, R. H. (2021). The Analysis of Indonesian EFL Argumentative Writing Using Toulmin's Model: The Structure and Struggles from the Learners. *Scope: Journal of English Language Teaching*, 5(2), 67. <https://doi.org/10.30998/scope.v5i2.8544>
- Toulmin, S. E. (2003). *The Uses of Argument* (edisi mutakhir). Cambridge University Press. <https://doi.org/10.1017/CBO9780511840005>
- Turós, M., Kenyeres, A. Z., Balla, G., Gazdag, E., Szabó, E., & Szűts, Z. (2025). A Toulmin Model Analysis of Student Argumentation on Artificial Intelligence. *Education Sciences*, 15(9), 1226. <https://doi.org/10.3390/educsci15091226>
