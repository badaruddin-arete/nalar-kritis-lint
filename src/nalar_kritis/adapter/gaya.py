"""Lembar gaya laporan HTML. Tanpa fon, skrip, atau sumber daya eksternal."""

CSS = """
:root{
  --kertas:#f7f5f0;--tinta:#1d1c1a;--redup:#5f5b54;--garis:#dcd6cb;--panel:#ffffff;
  --klaim:#7a1f3d;--data:#1f4e79;--jaminan:#2f6b3a;--dukungan:#0f6a6e;--kualifikasi:#8a5a00;--sanggahan:#a33a12;--lain:#77726a;
  --galat:#a1271b;--peringatan:#8a5a00;--saran:#1f4e79;
  --serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
}
*{box-sizing:border-box}
html{background:var(--kertas);color:var(--tinta)}
body{margin:0;font:16px/1.6 var(--sans)}
a{color:var(--data)}
a:focus-visible{outline:3px solid var(--data);outline-offset:2px}
.lewati{position:absolute;left:-999px}.lewati:focus{left:1rem;top:1rem;background:#fff;padding:.5rem 1rem;z-index:2}
header.kepala{border-bottom:1px solid var(--garis);background:var(--panel)}
.bingkai{max-width:72rem;margin:0 auto;padding:1.25rem 1.5rem}
.merek{font:600 .8rem/1 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--redup);text-decoration:none}
nav.utama{display:flex;gap:1.25rem;align-items:center;justify-content:space-between;flex-wrap:wrap}
nav.utama ul{display:flex;gap:1.25rem;list-style:none;margin:0;padding:0;font-size:.95rem}
h1{font:600 clamp(1.7rem,3.4vw,2.5rem)/1.15 var(--serif);margin:.4rem 0 .6rem;max-width:30ch}
h2{font:600 1.25rem/1.3 var(--sans);margin:2.2rem 0 .8rem}
h3{font:600 1.05rem/1.35 var(--sans);margin:0 0 .3rem}
.lead{color:var(--redup);max-width:62ch;margin:0}
.meta{font:.85rem/1.4 var(--mono);color:var(--redup)}
.tata{display:grid;grid-template-columns:minmax(0,1fr) 20rem;gap:2rem;align-items:start}
@media (max-width:60rem){.tata{grid-template-columns:1fr}.samping{position:static;order:-1}.esai,.temuan-panel{padding:1.25rem}}
.esai{background:var(--panel);border:1px solid var(--garis);border-radius:6px;padding:1.75rem 2rem;font:1.08rem/1.85 var(--serif)}
.esai p{margin:0 0 1.2rem}.esai p:last-child{margin:0}
.k{border-bottom:2px solid transparent;padding-bottom:1px}
.esai .k{border-bottom-width:1.5px}
.k .t{white-space:nowrap;font:600 .62rem/1 var(--mono);letter-spacing:.06em;text-transform:uppercase;vertical-align:super;margin-right:.15rem;padding:.1rem .25rem;border-radius:3px;color:#fff}
.k-klaim{border-color:color-mix(in srgb,var(--klaim) 55%,transparent)}.k-klaim .t{background:var(--klaim)}
.k-data{border-color:color-mix(in srgb,var(--data) 55%,transparent)}.k-data .t{background:var(--data)}
.k-jaminan{border-color:color-mix(in srgb,var(--jaminan) 55%,transparent)}.k-jaminan .t{background:var(--jaminan)}
.k-dukungan{border-color:color-mix(in srgb,var(--dukungan) 55%,transparent)}.k-dukungan .t{background:var(--dukungan)}
.k-kualifikasi{border-color:color-mix(in srgb,var(--kualifikasi) 55%,transparent)}.k-kualifikasi .t{background:var(--kualifikasi)}
.k-sanggahan{border-color:color-mix(in srgb,var(--sanggahan) 55%,transparent)}.k-sanggahan .t{background:var(--sanggahan)}
.k-lain .t{background:transparent;color:var(--lain);border:1px solid var(--garis)}
.k.tesis{background:linear-gradient(transparent 62%,#f1e3c7 62%)}
.k-lain{border-color:transparent}
sup.tanda{font:700 .7rem/1 var(--mono);margin-left:.1rem;color:var(--galat)}
sup.tanda a{text-decoration:none;color:var(--galat)}
.samping{position:sticky;top:1rem}
.temuan-panel{margin-top:1.5rem;padding:1.4rem 2rem}.temuan-panel h2{margin:0 0 .4rem}
.panel{background:var(--panel);border:1px solid var(--garis);border-radius:6px;padding:1.1rem 1.25rem;margin-bottom:1rem}
.tingkat{display:flex;align-items:baseline;gap:.6rem}
.tingkat b{font:600 2.6rem/1 var(--serif)}
.tingkat span{color:var(--redup)}
.tangga{display:grid;grid-template-columns:repeat(5,1fr);gap:4px;margin:.8rem 0 .4rem}
.tangga i{height:8px;border-radius:2px;background:var(--garis)}
.tangga i.isi{background:var(--tinta)}
.profil{display:grid;grid-template-columns:7.5rem 1fr 2rem;gap:.35rem .6rem;align-items:center;font-size:.9rem;margin:0 0 .7rem}
.profil dt{color:var(--redup)}.profil dd{margin:0}
.batang{height:8px;border-radius:2px;background:var(--garis);overflow:hidden}
.batang span{display:block;height:100%}
.angka{font:600 .9rem var(--mono);text-align:right}
ol.temuan{list-style:none;margin:0;padding:0;counter-reset:t}
ol.temuan li{border-top:1px solid var(--garis);padding:.85rem 0}
ol.temuan li:first-child{border-top:0}
.label{display:inline-block;font:600 .7rem/1 var(--mono);letter-spacing:.05em;text-transform:uppercase;padding:.25rem .4rem;border-radius:3px;border:1px solid currentColor;margin-right:.4rem}
.galat{color:var(--galat)}.peringatan{color:var(--peringatan)}.saran{color:var(--saran)}
.catatan{margin-top:.7rem}
.pesan{margin:.35rem 0 .2rem}.anjuran{margin:0;color:var(--redup);font-size:.93rem}
table{width:100%;border-collapse:collapse;background:var(--panel);border:1px solid var(--garis);border-radius:6px;font-size:.95rem}
th,td{text-align:left;padding:.7rem .9rem;border-bottom:1px solid var(--garis);vertical-align:top}
th{font:600 .75rem/1.2 var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--redup)}
td.num{font-family:var(--mono);text-align:right}
.sumber{display:block;font-size:.78rem;margin-top:.2rem}
td.kode{font-family:var(--mono);white-space:nowrap}
table.pengguna th[scope=row]{font:600 .95rem/1.4 var(--sans);text-transform:none;letter-spacing:0;color:var(--tinta);width:14rem}
table.pengguna code{font:.85rem/1.5 var(--mono);white-space:nowrap}
.daftar-aturan{margin:1.4rem 0 .5rem}
@media (max-width:40rem){table.pengguna code{white-space:normal;word-break:break-word}table{font-size:.88rem}th,td{padding:.55rem .6rem}}
.aturan{display:grid;gap:1rem}
.aturan article{background:var(--panel);border:1px solid var(--garis);border-radius:6px;padding:1.2rem 1.4rem;scroll-margin-top:1rem}
.aturan article:target{outline:2px solid var(--data)}
.aturan p{margin:.4rem 0;max-width:70ch}
.rujukan{font-size:.88rem;color:var(--redup)}
.legenda{display:flex;flex-wrap:wrap;gap:.6rem 1rem;font-size:.85rem;margin:.2rem 0 1.2rem}
.legenda .k{border-bottom-width:2px}
pre{background:#1d1c1a;color:#f3efe6;padding:1rem 1.2rem;border-radius:6px;overflow:auto;font:.9rem/1.6 var(--mono)}
footer{border-top:1px solid var(--garis);margin-top:3rem;color:var(--redup);font-size:.85rem}
@media print{header.kepala,footer,.lewati{display:none}.esai,.panel{border:0;padding:0}body{font-size:12pt}}
"""
