"""Irisan 1 — primitif: integer prefiks & string/Huffman."""
import sys

sys.path.insert(0, ".")

from hpackku import (GalatHPACK, Pembaca, enkode_integer,
                     enkode_string, dekode_string, huffman_dekode,
                     huffman_enkode)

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


# C.1.1: 10 dengan prefiks 5-bit -> satu byte, nilai di prefiks
cek(enkode_integer(10, 5) == bytes([10]), "C.1.1: 10 -> 0x0a")
# C.1.2: 1337 -> prefiks 31, lalu 154, lalu 10
cek(enkode_integer(1337, 5) == bytes([31, 154, 10]),
    "C.1.2: 1337 -> 1f 9a 0a")
# C.1.3: 42 mulai di batas byte (prefiks 8-bit) -> 0x2a
cek(enkode_integer(42, 8) == bytes([42]), "C.1.3: 42 -> 0x2a")
# Awalan pola representasi ikut di byte pertama
cek(enkode_integer(10, 5, 0xE0) == bytes([0xEA]), "awalan 111xxxxx")

# Dekode balik untuk rentang nilai & semua lebar prefiks
for bits in (4, 5, 6, 7, 8):
    for nilai in (0, 1, 10, 30, 31, 32, 127, 128, 300, 1337, 100000):
        p = Pembaca(enkode_integer(nilai, bits))
        cek(p.integer(bits) == nilai, f"integer {nilai}/{bits} bit")

# String polos & Huffman
cek(dekode_string(Pembaca(enkode_string("halo", False))) == "halo",
    "string polos")
cek(enkode_string("halo", False)[0] & 0x80 == 0, "bendera H=0")

# Contoh Huffman C.4.1: www.example.com terkompres
mentah = bytes.fromhex("f1e3c2e5f23a6ba0ab90f4ff")
cek(huffman_dekode(mentah) == b"www.example.com",
    "C.4.1: Huffman www.example.com")
cek(huffman_enkode(b"www.example.com") == mentah,
    "C.4.1: enkode Huffman byte-exact")

# Round-trip semua 256 simbol byte + rentang acak
import random
rng = random.Random(35)
for sim in range(256):
    cek(huffman_dekode(huffman_enkode(bytes([sim]))) == bytes([sim]),
        f"simbol {sim}")
for _ in range(50):
    data = bytes(rng.randrange(256) for _ in range(rng.randrange(40)))
    cek(huffman_dekode(huffman_enkode(data)) == data, "acak Huffman")

# Padding: sisa serba-1 sah; mengandung 0 / EOS eksplisit = galat
cek_galat(lambda: huffman_dekode(bytes([0xFF])),
          "EOS eksplisit (padding 8 bit 1) ditolak sbg simbol")
cek_galat(lambda: huffman_dekode(
    huffman_enkode(b"a")[:-1] + bytes([huffman_enkode(b"a")[-1] & 0xF0])),
    "padding rusak ditolak")
cek_galat(lambda: dekode_string(Pembaca(b"\x84\x01\x02")),
          "string terpotong ditolak")

print(f"irisan 1: {lulus} cek lulus")
