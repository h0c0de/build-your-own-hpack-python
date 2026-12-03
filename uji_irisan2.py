"""Irisan 2 — dekoder penuh melawan Appendix C.

Setiap blok rangkaian didekode berurutan pada SATU Dekoder;
daftar header, isi tabel dinamis, dan ukurannya diperiksa
sesudah SETIAP blok — persis keadaan yang dicetak RFC.
"""
import sys

sys.path.insert(0, ".")

from hpackku import Dekoder, GalatHPACK
from uji_bersama import (REQ_HEKS_HUFFMAN, REQ_HEKS_TANPA, REQ_HEADER,
                         REQ_TABEL, REQ_UKURAN, RESP_HEKS_HUFFMAN,
                         RESP_HEKS_TANPA, RESP_HEADER, RESP_TABEL,
                         RESP_UKURAN)

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1


def cek_galat(fungsi, pesan):
    global lulus
    try:
        fungsi()
    except GalatHPACK:
        lulus += 1
        return
    raise AssertionError(f"tidak naik GalatHPACK: {pesan}")


def jalankan_rangkaian(heks, header, tabel, ukuran, maks, label):
    d = Dekoder(maks_tabel=maks)
    for i, h in enumerate(heks):
        hasil = d.dekode(bytes.fromhex(h))
        cek(hasil == header[i], f"{label} blok {i + 1}: header")
        cek(d.tabel.entri == tabel[i],
            f"{label} blok {i + 1}: isi tabel dinamis")
        cek(d.tabel.ukuran == ukuran[i],
            f"{label} blok {i + 1}: ukuran tabel {d.tabel.ukuran}")


# C.2 satu-satu
d = Dekoder()
cek(d.dekode(bytes.fromhex(
    "400a637573746f6d2d6b65790d637573746f6d2d686561646572"))
    == [("custom-key", "custom-header")], "C.2.1 literal indexing")
cek(d.tabel.entri == [("custom-key", "custom-header")],
    "C.2.1 masuk tabel dinamis")
d = Dekoder()
cek(d.dekode(bytes.fromhex("040c2f73616d706c652f70617468"))
    == [(":path", "/sample/path")], "C.2.2 tanpa indexing")
cek(d.tabel.entri == [], "C.2.2 tabel tetap kosong")
d = Dekoder()
cek(d.dekode(bytes.fromhex("100870617373776f726406736563726574"))
    == [("password", "secret")], "C.2.3 never indexed")
cek(d.dekode(b"\x82") == [(":method", "GET")], "C.2.4 indexed")

# C.3 & C.4 (tabel bawaan 4096), C.5 & C.6 (maks 256 via SETTINGS)
jalankan_rangkaian(REQ_HEKS_TANPA, REQ_HEADER, REQ_TABEL, REQ_UKURAN,
                   4096, "C.3")
jalankan_rangkaian(REQ_HEKS_HUFFMAN, REQ_HEADER, REQ_TABEL, REQ_UKURAN,
                   4096, "C.4")
jalankan_rangkaian(RESP_HEKS_TANPA, RESP_HEADER, RESP_TABEL,
                   RESP_UKURAN, 256, "C.5")
jalankan_rangkaian(RESP_HEKS_HUFFMAN, RESP_HEADER, RESP_TABEL,
                   RESP_UKURAN, 256, "C.6")

# Galat-galat protokol
cek_galat(lambda: Dekoder().dekode(b"\x80"), "indeks 0 ditolak")
cek_galat(lambda: Dekoder().dekode(b"\xbe"), "indeks liar ditolak")
cek_galat(lambda: Dekoder(maks_tabel=100).dekode(
    bytes([0x3F, 0xE2, 0x1F])), "pembaruan ukuran > batas ditolak")
d = Dekoder()
d.dekode(bytes.fromhex(REQ_HEKS_TANPA[0]))
cek_galat(lambda: d.dekode(b"\x82\x20"), "pembaruan ukuran di "
          "tengah blok ditolak")
cek_galat(lambda: Dekoder().dekode(b"\x82\xff"),
          "blok terpotong ditolak")

print(f"irisan 2: {lulus} cek lulus")
