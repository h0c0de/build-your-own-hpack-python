# Rencana — Build 35: HPACK (RFC 7541)

Sumber: teks RFC 7541 utuh (di `../hpack-ref/rfc7541.txt`).
Wasit: pustaka `hpack` 4.2.0 (venv `../hpack-ref/venv`) untuk
diferensial, dan — di atasnya — contoh terkerjakan resmi
Appendix C yang mematok byte DAN keadaan tabel dinamis.

## Lingkup

- Integer berkode prefiks (§5.1), string literal polos &
  Huffman (§5.2), tabel statis 61 entri (Appendix A), tabel
  dinamis dengan pengusiran FIFO (§4), empat bentuk
  representasi field (§6.1–6.2), pembaruan ukuran tabel
  dinamis (§6.3).
- Tabel Huffman (257 simbol, Appendix B) dan tabel statis
  DIEKSTRAK dari teks RFC oleh skrip, bukan diketik ulang.
- Enkoder berstrategi terdokumentasi: cocok persis → indexed;
  nama cocok → literal indexing memakai indeks nama; selain
  itu literal indexing nama penuh; Huffman bila lebih pendek.
  Strategi ini yang harus mereproduksi C.3/C.4/C.5/C.6
  byte-exact — contoh RFC memang dibangun dengan strategi itu.

## Irisan

- [x] Irisan 1 — primitif: integer prefiks (contoh C.1),
      string + codec Huffman (semua 257 simbol round-trip;
      string Huffman contoh C.4 terdekode), aturan padding
      (sisa bit harus awalan EOS serba-1, ≤7 bit; EOS di
      tengah string = galat).
- [x] Irisan 2 — dekoder penuh: empat representasi, tabel
      dinamis + pengusiran, pembaruan ukuran; contoh C.2
      satu-satu dan rangkaian C.3 + C.5 dengan keadaan tabel
      dinamis diperiksa sesudah SETIAP blok.
- [x] Irisan 3 — enkoder: rangkaian C.4 + C.6 (versi Huffman)
      byte-exact; diferensial dua arah vs `hpack` (daftar
      header acak terseed: byte mereka kubaca, byteku mereka
      baca, hasil sama); stres pengusiran (ukuran tabel kecil).
- [x] README + CATATAN lengkap. Total 583 cek
      (372+47+164), semua lulus.
- [x] Terbit di github.com/h0c0de/build-your-own-hpack-python
