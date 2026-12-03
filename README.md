# Build Your Own HPACK (RFC 7541)

Implementasi HPACK — format kompresi header HTTP/2 — dari
nol dengan Python murni, mengikuti teks RFC 7541 pasal demi
pasal: integer berkode prefiks, tabel statis + dinamis
dengan pengusiran FIFO, dan Huffman statis 257 simbol.

Bagian dari seri *build-your-own-x* (build ke-35).

## Isi

- `hpackku.py` — implementasinya: `Enkoder` & `Dekoder`
  berkeadaan (satu objek per arah koneksi), `TabelDinamis`,
  primitif integer/string/Huffman.
- `tabel.py` — tabel statis (Appendix A) dan kode Huffman
  (Appendix B) yang **diekstrak dari teks RFC** oleh skrip,
  bukan diketik ulang.
- `uji_bersama.py` — konstanta uji: hex dump + daftar header
  + keadaan tabel dinamis resmi Appendix C.
- `uji_irisan1.py` — primitif: contoh integer C.1, Huffman
  round-trip semua simbol, aturan padding.
- `uji_irisan2.py` — dekoder: contoh C.2 dan rangkaian
  C.3–C.6 dengan keadaan tabel diperiksa sesudah tiap blok.
- `uji_irisan3.py` — enkoder byte-exact atas 12 blok
  Appendix C + diferensial silang-dekode melawan pustaka
  `hpack`.
- `CATATAN.md` — konsep inti dan temuan selama pembangunan.
- `RENCANA.md` — rencana irisan dan pagar selesai.

## Bukti

- **583 cek, semua lulus**, termasuk: 12 blok contoh resmi
  RFC 7541 Appendix C terdekode DAN terenkode byte-exact
  (dengan isi tabel dinamis cocok di tiap langkah), serta
  diferensial dua arah melawan pustaka `hpack` 4.2.0.

## Menjalankan uji

```bash
python3 -m venv venv && venv/bin/pip install hpack
venv/bin/python uji_irisan1.py
venv/bin/python uji_irisan2.py
venv/bin/python uji_irisan3.py
```

## Contoh pakai

```python
from hpackku import Dekoder, Enkoder

enk, dek = Enkoder(), Dekoder()
blok = enk.enkode([(":method", "GET"), (":path", "/"),
                   (":authority", "contoh.id")])
assert dek.dekode(blok) == [(":method", "GET"),
                            (":path", "/"),
                            (":authority", "contoh.id")]
```

Catatan: nama/nilai header diperlakukan sebagai string
latin-1 (peta 1:1 ke oktet) — HPACK sendiri memperlakukan
string sebagai oktet buram.
