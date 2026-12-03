# Catatan — Build 35: HPACK (RFC 7541)

## Konsep inti

- HPACK mengompres daftar header HTTP/2 dengan tiga alat:
  integer berkode prefiks (panjang variabel menempel pada
  bit sisa byte pertama), pengindeksan (tabel statis 61 entri
  + tabel dinamis per-koneksi yang berevolusi), dan Huffman
  statis 257 simbol untuk string literal.
- Tabel dinamis dihitung bukan dari jumlah entri melainkan
  anggaran byte: `len(nama) + len(nilai) + 32` per entri,
  pengusiran FIFO dari yang tertua. Indeks gabungan: statis
  1–61, dinamis mulai 62 dengan yang terbaru paling kecil.
- Karena enkoder dan dekoder memelihara tabel yang sama,
  satu kesalahan pengusiran mengacaukan seluruh sisa
  koneksi — itulah sebabnya uji memeriksa keadaan tabel
  sesudah SETIAP blok, bukan hanya header hasil dekode.

## Temuan

- **Ekstraksi tabel**: baris Huffman untuk karakter tercetak
  berformat `' ' ( 32)` dengan `[ 6]` berjarak — pola pertama
  hanya menangkap 183/257 simbol. Sesudah format dilonggarkan,
  257/257 tertangkap dan tiap baris terverifikasi silang:
  string bit == nilai hex.
- **Daftar header C.5.3 kubaca dari teks RFC, bukan ingatan**:
  blok ketiga memuat `cache-control: private` (indexed 65)
  DAN `location` (indexed 64) di samping date baru — daftar
  rekaanku dari ingatan gagal di dekoder maupun enkoder,
  teks resmi memperbaikinya.
- **Huffman dipakai juga saat seri**: enkode "307" versi
  Huffman panjangnya 3 byte, sama dengan mentahnya — dan
  C.6.2 tetap memakai Huffman (`83 640eff`). Aturan enkoder
  contoh RFC berarti `<=`, bukan `<`. Tertangkap karena
  C.6.2 byte-diff persis di field itu.
- **Pengusiran terjadi di tengah blok**: menyisipkan date
  baru pada C.5.3 mengusir cache-control SEBELUM location
  dibaca sebagai indexed 64 — urutan sisip-lalu-usir per
  entri (bukan per blok) adalah satu-satunya model yang
  mereproduksi keadaan tabel RFC di semua blok.
- Padding Huffman sah hanya bila sisa bit ≤7 dan serba 1
  (awalan kode EOS yang 30 bit serba 1); EOS yang muncul
  sebagai simbol di tengah string adalah galat protokol.

## Hasil uji

- Irisan 1: 372 cek — contoh integer C.1, round-trip Huffman
  256 simbol + acak, string C.4.1 byte-exact dua arah.
- Irisan 2: 47 cek — C.2 satu-satu; rangkaian C.3/C.4/C.5/C.6
  terdekode dengan header + isi tabel + ukuran tabel cocok
  di semua 12 blok; 5 kelas galat protokol ditolak.
- Irisan 3: 164 cek — enkoder mereproduksi 12 blok Appendix C
  byte-exact; diferensial silang-dekode 60 putaran vs pustaka
  `hpack` 4.2.0 dua arah; stres pengusiran tabel 128 byte;
  pembaruan ukuran §6.3 diterima dekoder wasit.

Total: **583 cek, semua lulus.**
