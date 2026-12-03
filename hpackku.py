"""hpackku — HPACK: kompresi header HTTP/2 (RFC 7541).

Tiga lapis persis struktur RFC-nya: primitif (integer berkode
prefiks §5.1, string polos/Huffman §5.2), tabel (statis
Appendix A + dinamis §4 dengan pengusiran FIFO), dan
representasi field (§6) yang dirakit Dekoder & Enkoder.

Tabel Huffman & statis hidup di tabel.py — diekstrak dari
teks RFC, bukan diketik ulang.
"""

from tabel import KODE_HUFFMAN, TABEL_STATIS

BATAS_TABEL_BAWAAN = 4096


class GalatHPACK(Exception):
    pass


# ------------------------------------------------------------------
# Integer berkode prefiks (§5.1)

def enkode_integer(nilai, bits_prefiks, awalan=0):
    """awalan: bit-bit pola representasi di atas prefiks."""
    maks = (1 << bits_prefiks) - 1
    keluar = bytearray()
    if nilai < maks:
        keluar.append(awalan | nilai)
        return bytes(keluar)
    keluar.append(awalan | maks)
    nilai -= maks
    while nilai >= 128:
        keluar.append((nilai % 128) + 128)
        nilai //= 128
    keluar.append(nilai)
    return bytes(keluar)


class Pembaca:
    def __init__(self, data):
        self.data = data
        self.pos = 0

    def byte(self):
        if self.pos >= len(self.data):
            raise GalatHPACK("blok habis tak terduga")
        b = self.data[self.pos]
        self.pos += 1
        return b

    def ambil(self, n):
        if self.pos + n > len(self.data):
            raise GalatHPACK("blok habis tak terduga")
        potong = self.data[self.pos:self.pos + n]
        self.pos += n
        return potong

    def integer(self, bits_prefiks):
        b = self.byte()
        maks = (1 << bits_prefiks) - 1
        nilai = b & maks
        if nilai < maks:
            return nilai
        geser = 0
        while True:
            b = self.byte()
            nilai += (b & 0x7F) << geser
            geser += 7
            if not (b & 0x80):
                return nilai
            if geser > 56:
                raise GalatHPACK("integer prefiks terlalu panjang")

    def sisa(self):
        return len(self.data) - self.pos


# ------------------------------------------------------------------
# Huffman (§5.2 + Appendix B)

_DEKODE_HUFFMAN = {(panjang, kode): sim
                   for sim, (kode, panjang) in KODE_HUFFMAN.items()}


def huffman_enkode(data):
    akumulator = 0
    jumlah_bit = 0
    keluar = bytearray()
    for byte in data:
        kode, panjang = KODE_HUFFMAN[byte]
        akumulator = (akumulator << panjang) | kode
        jumlah_bit += panjang
        while jumlah_bit >= 8:
            jumlah_bit -= 8
            keluar.append((akumulator >> jumlah_bit) & 0xFF)
        akumulator &= (1 << jumlah_bit) - 1
    if jumlah_bit:
        # Padding: awalan kode EOS (serba 1) sampai batas byte.
        pad = 8 - jumlah_bit
        akumulator = (akumulator << pad) | ((1 << pad) - 1)
        keluar.append(akumulator & 0xFF)
    return bytes(keluar)


def huffman_dekode(data):
    keluar = bytearray()
    kode = 0
    panjang = 0
    for byte in data:
        for geser in range(7, -1, -1):
            kode = (kode << 1) | ((byte >> geser) & 1)
            panjang += 1
            sim = _DEKODE_HUFFMAN.get((panjang, kode))
            if sim is not None:
                if sim == 256:
                    raise GalatHPACK("simbol EOS di dalam string")
                keluar.append(sim)
                kode = 0
                panjang = 0
            elif panjang > 30:
                raise GalatHPACK("kode Huffman tidak sah")
    if panjang:
        # Sisa bit harus padding: serba 1 dan paling banyak 7 bit
        # (awalan kode EOS); mengandung 0 = simbol terpotong.
        if panjang > 7 or kode != (1 << panjang) - 1:
            raise GalatHPACK("padding Huffman tidak sah")
    return bytes(keluar)


# ------------------------------------------------------------------
# String literal (§5.2)

def enkode_string(teks, pakai_huffman=True):
    mentah = teks.encode("latin-1") if isinstance(teks, str) else teks
    if pakai_huffman:
        terkompres = huffman_enkode(mentah)
        # Seri (<=, bukan <): contoh RFC memakai Huffman juga
        # saat panjangnya seri — "307" 3 byte dua-duanya (C.6.2).
        if len(terkompres) <= len(mentah):
            return enkode_integer(len(terkompres), 7, 0x80) + terkompres
    return enkode_integer(len(mentah), 7, 0x00) + mentah


def dekode_string(pembaca):
    b = pembaca.data[pembaca.pos] if pembaca.sisa() else None
    if b is None:
        raise GalatHPACK("string diharapkan")
    pakai_huffman = bool(b & 0x80)
    panjang = pembaca.integer(7)
    mentah = pembaca.ambil(panjang)
    if pakai_huffman:
        mentah = huffman_dekode(mentah)
    return mentah.decode("latin-1")


# ------------------------------------------------------------------
# Tabel dinamis (§4)

def _ukuran_entri(nama, nilai):
    return len(nama) + len(nilai) + 32


class TabelDinamis:
    """Entri terbaru di depan (indeks gabungan terkecil)."""

    def __init__(self, maks=BATAS_TABEL_BAWAAN):
        self.entri = []              # [(nama, nilai)] terbaru dulu
        self.ukuran = 0
        self.maks = maks

    def atur_maks(self, maks):
        self.maks = maks
        self._usir()

    def _usir(self):
        while self.ukuran > self.maks and self.entri:
            nama, nilai = self.entri.pop()
            self.ukuran -= _ukuran_entri(nama, nilai)

    def tambah(self, nama, nilai):
        if _ukuran_entri(nama, nilai) > self.maks:
            self.entri.clear()
            self.ukuran = 0
            return
        self.entri.insert(0, (nama, nilai))
        self.ukuran += _ukuran_entri(nama, nilai)
        self._usir()

    def cari(self, indeks_gabungan):
        """Indeks 1-based gabungan: statis dulu, lalu dinamis."""
        if indeks_gabungan <= len(TABEL_STATIS):
            return TABEL_STATIS[indeks_gabungan - 1]
        i = indeks_gabungan - len(TABEL_STATIS) - 1
        if 0 <= i < len(self.entri):
            return self.entri[i]
        raise GalatHPACK(f"indeks {indeks_gabungan} di luar tabel")


# ------------------------------------------------------------------
# Dekoder (§3)

class Dekoder:
    def __init__(self, maks_tabel=BATAS_TABEL_BAWAAN):
        self.tabel = TabelDinamis(maks_tabel)
        self.maks_pengaturan = maks_tabel

    def dekode(self, blok):
        p = Pembaca(blok)
        hasil = []
        awal = True
        while p.sisa() > 0:
            b = blok[p.pos]
            if b & 0x80:                       # Indexed (§6.1)
                indeks = p.integer(7)
                if indeks == 0:
                    raise GalatHPACK("indeks 0 tidak sah")
                hasil.append(self.tabel.cari(indeks))
            elif b & 0x40:                     # Literal + indexing (§6.2.1)
                hasil.append(self._literal(p, 6, indeks_baru=True))
            elif b & 0x20:                     # Ukuran tabel (§6.3)
                if not awal:
                    raise GalatHPACK(
                        "pembaruan ukuran tabel harus di awal blok")
                baru = p.integer(5)
                if baru > self.maks_pengaturan:
                    raise GalatHPACK(
                        "ukuran tabel dinamis melewati batas pengaturan")
                self.tabel.atur_maks(baru)
            elif b & 0x10:                     # Never indexed (§6.2.3)
                hasil.append(self._literal(p, 4, indeks_baru=False))
            else:                              # Tanpa indexing (§6.2.2)
                hasil.append(self._literal(p, 4, indeks_baru=False))
            awal = False
        return hasil

    def _literal(self, p, bits_prefiks, indeks_baru):
        indeks = p.integer(bits_prefiks)
        if indeks == 0:
            nama = dekode_string(p)
        else:
            nama = self.tabel.cari(indeks)[0]
        nilai = dekode_string(p)
        if indeks_baru:
            self.tabel.tambah(nama, nilai)
        return (nama, nilai)


# ------------------------------------------------------------------
# Enkoder

class Enkoder:
    """Strategi: cocok persis -> indexed; nama cocok -> literal
    incremental berindeks nama; selain itu literal incremental
    bernama penuh. Semua literal masuk tabel dinamis, persis
    strategi yang membangun contoh Appendix C."""

    def __init__(self, maks_tabel=BATAS_TABEL_BAWAAN):
        self.tabel = TabelDinamis(maks_tabel)
        self._maks_baru = None

    def atur_ukuran_maks(self, maks):
        self._maks_baru = maks

    def _cari_persis(self, nama, nilai):
        for i, (n, v) in enumerate(TABEL_STATIS):
            if n == nama and v == nilai:
                return i + 1
        for i, (n, v) in enumerate(self.tabel.entri):
            if n == nama and v == nilai:
                return len(TABEL_STATIS) + i + 1
        return None

    def _cari_nama(self, nama):
        for i, (n, _) in enumerate(TABEL_STATIS):
            if n == nama:
                return i + 1
        for i, (n, _) in enumerate(self.tabel.entri):
            if n == nama:
                return len(TABEL_STATIS) + i + 1
        return None

    def enkode(self, daftar_header, pakai_huffman=True):
        keluar = bytearray()
        if self._maks_baru is not None:
            keluar += enkode_integer(self._maks_baru, 5, 0x20)
            self.tabel.atur_maks(self._maks_baru)
            self._maks_baru = None
        for nama, nilai in daftar_header:
            indeks = self._cari_persis(nama, nilai)
            if indeks is not None:
                keluar += enkode_integer(indeks, 7, 0x80)
                continue
            indeks_nama = self._cari_nama(nama)
            if indeks_nama is not None:
                keluar += enkode_integer(indeks_nama, 6, 0x40)
            else:
                keluar += enkode_integer(0, 6, 0x40)
                keluar += enkode_string(nama, pakai_huffman)
            keluar += enkode_string(nilai, pakai_huffman)
            self.tabel.tambah(nama, nilai)
        return bytes(keluar)
