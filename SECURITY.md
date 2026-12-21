# Kebijakan Keamanan

## Versi yang didukung

| Versi | Dukungan perbaikan keamanan |
| --- | --- |
| 1.0.x | Ya |
| < 1.0 | Tidak |

## Sifat data

`nalar-kritis-lint` membaca berkas teks (`.md`, `.markdown`, `.txt`) atau masukan standar di komputer pengguna, lalu menulis laporan ke layar atau ke berkas yang ditunjuk. Program tidak mengirim data ke jaringan, tidak memanggil model bahasa daring, tidak menyimpan kredensial, dan tidak membutuhkan akun.

Teks contoh di `data/contoh/` dan korpus di `data/korpus/` ditulis untuk repositori ini; nama sekolah, survei, dan angka di dalamnya rekaan. Tulisan siswa yang nyata adalah data pribadi. Tulisan seperti itu tidak boleh dimasukkan ke repositori ini, ke *issue*, atau ke laporan keamanan. Folder `tugas/`, `esai-siswa/`, dan `rekap-kelas/` sudah masuk `.gitignore` sebagai tempat kerja lokal, karena rekap kelas memuat ulang seluruh teks siswa.

## Model ancaman

| Ancaman | Dampak | Perlindungan pada v1.0 | Rencana |
| --- | --- | --- | --- |
| Teks masukan berisi tag HTML atau skrip | Skrip berjalan saat laporan HTML dibuka (XSS) | Seluruh teks dari masukan, termasuk nama berkas, melewati `html.escape`. Laporan tidak memuat skrip, fon, atau sumber daya eksternal, dan memasang CSP `default-src 'none'` melalui tag `meta`. Diuji dengan masukan berisi `<script>` dan `<img onerror>` | Tidak ada |
| Pola ekspresi reguler dengan *backtracking* berlebihan pada leksikon pengganti (`--leksikon`) | Pemeriksaan berjalan sangat lama (ReDoS) | Leksikon bawaan hanya memakai kuantor terbatas (`{0,140}`) di dalam satu kalimat. Leksikon pengganti divalidasi skemanya, tetapi isi polanya dipercaya sebagai pilihan pengguna | Batas waktu per kalimat |
| Berkas masukan sangat besar | Memori dan waktu proses habis | Berkas di atas 2.000.000 bita ditolak sebelum dibaca | Batas yang dapat diatur |
| Berkas bukan UTF-8 atau berisi BOM dan akhir baris CRLF | Offset baris dan kolom keliru | BOM dibuang, CRLF dinormalkan, berkas bukan UTF-8 ditolak dengan posisi bita yang salah | Tidak ada |
| Laporan SARIF atau Markdown dibagikan | Potongan tulisan siswa ikut terbaca orang lain | Pesan temuan hanya mengutip paling banyak 60 karakter dari kalimat yang ditandai. Laporan JSON dan HTML memuat teks utuh; perlakukan keduanya seperti tulisan aslinya | Opsi penyamaran kutipan |
| Hasil pemeriksaan dibaca sebagai nilai | Siswa dinilai oleh heuristik, bukan oleh guru | README, laporan HTML, dan dokumen metodologi menyatakan bahwa hasil adalah umpan balik formatif. Aturan sesat pikir selalu berkeparahan `saran` | Tidak ada |

## Batasan Teknis v1.0 & Peta Jalan v1.1

1. Pengenal peran bekerja pada tingkat kalimat dengan penanda wacana. Klaim atau data yang tidak memakai penanda dapat terlewat; angka ketepatan ada di [docs/METODOLOGI.md](docs/METODOLOGI.md#hasil-evaluasi).
2. Jalur berkas dan leksikon pengganti dipercaya sebagai pilihan pengguna. Jangan menjalankan `nalar periksa --leksikon` dengan berkas dari sumber yang tidak tepercaya.
3. Laporan HTML adalah berkas statis. Siapa pun yang menerima berkas itu dapat membaca seluruh isinya.

## Pemeliharaan dependensi

Dependabot (`.github/dependabot.yml`) memeriksa dependensi `uv` dan GitHub Actions setiap pekan. Seluruh *action* di alur kerja dipasang pada *commit* SHA. `uv.lock` mengunci versi dependensi yang diuji di CI.

## Di luar cakupan

Keamanan sistem operasi pengguna, isi tulisan yang diperiksa, dan keputusan penilaian yang diambil berdasarkan laporan.

## Melaporkan celah keamanan

Mohon jangan membuka *issue* publik untuk celah keamanan. Laporkan secara privat melalui **Security → Report a vulnerability** (GitHub Private Vulnerability Reporting) pada repositori ini. Sertakan:

1. Versi atau *commit* yang diuji.
2. Langkah reproduksi dengan teks rekaan, bukan tulisan siswa yang nyata.
3. Dampak yang diperkirakan.

Penyusun akan mengonfirmasi penerimaan laporan dan membahas jadwal perbaikan melalui kanal yang sama.
