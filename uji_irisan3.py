"""Irisan 3 — enkoder byte-exact Appendix C + diferensial.

Byte rangkaian C.3–C.6 harus direproduksi PERSIS oleh
Enkoder berstrategi terdokumentasi. Diferensial melawan
pustaka `hpack` bersifat silang-dekode (strategi enkoder
boleh beda; hasil dekode tidak boleh).
"""
import random
import sys

sys.path.insert(0, ".")

from hpack import Decoder as DekoderWasit, Encoder as EnkoderWasit

from hpackku import Dekoder, Enkoder
from uji_bersama import (REQ_HEKS_HUFFMAN, REQ_HEKS_TANPA, REQ_HEADER,
                         RESP_HEKS_HUFFMAN, RESP_HEKS_TANPA, RESP_HEADER)

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1


def rangkaian_enkode(header_list, heks, maks, pakai_huffman, label):
    e = Enkoder(maks_tabel=maks)
    for i, header in enumerate(header_list):
        hasil = e.enkode(header, pakai_huffman=pakai_huffman)
        cek(hasil == bytes.fromhex(heks[i]),
            f"{label} blok {i + 1}: {hasil.hex()} != {heks[i]}")


rangkaian_enkode(REQ_HEADER, REQ_HEKS_TANPA, 4096, False, "C.3 enkode")
rangkaian_enkode(REQ_HEADER, REQ_HEKS_HUFFMAN, 4096, True, "C.4 enkode")
rangkaian_enkode(RESP_HEADER, RESP_HEKS_TANPA, 256, False, "C.5 enkode")
rangkaian_enkode(RESP_HEADER, RESP_HEKS_HUFFMAN, 256, True, "C.6 enkode")

# Diferensial silang dengan pustaka hpack: rangkaian blok pada
# satu "koneksi" (tabel dinamis berevolusi), dua arah.
rng = random.Random(350)
NAMA = [":method", ":path", ":status", ":authority", "date",
        "cache-control", "x-kustom", "content-type", "cookie"]
NILAI = ["GET", "/", "200", "contoh.id", "private", "no-cache",
         "teks/html", "a=1; b=2", "nilai-panjang-" + "x" * 40,
         "Mon, 21 Oct 2013 20:13:21 GMT", ""]
enk_w, dek_w = EnkoderWasit(), DekoderWasit()
enk_k, dek_k = Enkoder(), Dekoder()
for putaran in range(60):
    header = [(rng.choice(NAMA), rng.choice(NILAI))
              for _ in range(rng.randrange(1, 6))]
    byte_w = enk_w.encode(header)
    cek(dek_k.dekode(byte_w) == header,
        f"putaran {putaran}: byte wasit kubaca")
    byte_k = enk_k.enkode(header)
    hasil_w = [(n, v) for n, v in dek_w.decode(byte_k)]
    cek(hasil_w == header, f"putaran {putaran}: byteku wasit baca")

# Stres pengusiran: tabel kecil 128 byte, header besar beruntun;
# kedua sisi harus tetap sinkron.
enk, dek = Enkoder(maks_tabel=128), Dekoder(maks_tabel=128)
for i in range(30):
    header = [("x-besar", "y" * (20 + i)), (":path", f"/{i}")]
    cek(dek.dekode(enk.enkode(header)) == header,
        f"pengusiran putaran {i}")
cek(dek.tabel.maks == 128 and dek.tabel.ukuran <= 128,
    "ukuran tabel tak pernah melewati batas")

# Pembaruan ukuran tabel lewat enkoder (jalur §6.3) dibaca wasit
enk2, dek2 = Enkoder(), DekoderWasit()
enk2.atur_ukuran_maks(100)
blok = enk2.enkode([(":method", "GET")])
cek([(n, v) for n, v in dek2.decode(blok)] == [(":method", "GET")],
    "pembaruan ukuran §6.3 diterima wasit")

print(f"irisan 3: {lulus} cek lulus")
