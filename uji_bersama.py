"""Konstanta uji: contoh resmi RFC 7541 Appendix C, diekstrak
dari teks RFC (hex dump + daftar header + keadaan tabel
dinamis sesudah dekode, persis cetakan RFC).

Jalankan uji dengan Python venv wasit:
../hpack-ref/venv/bin/python uji_irisanN.py
"""

# --- C.3/C.4: rangkaian request yang sama, tanpa/dengan Huffman
REQ_HEKS_TANPA = [
    "828684410f7777772e6578616d706c652e636f6d",
    "828684be58086e6f2d6361636865",
    "828785bf400a637573746f6d2d6b65790c637573746f6d2d76616c7565",
]
REQ_HEKS_HUFFMAN = [
    "828684418cf1e3c2e5f23a6ba0ab90f4ff",
    "828684be5886a8eb10649cbf",
    "828785bf408825a849e95ba97d7f8925a849e95bb8e8b4bf",
]
REQ_HEADER = [
    [(":method", "GET"), (":scheme", "http"), (":path", "/"),
     (":authority", "www.example.com")],
    [(":method", "GET"), (":scheme", "http"), (":path", "/"),
     (":authority", "www.example.com"),
     ("cache-control", "no-cache")],
    [(":method", "GET"), (":scheme", "https"),
     (":path", "/index.html"), (":authority", "www.example.com"),
     ("custom-key", "custom-value")],
]
# Keadaan tabel dinamis (terbaru dulu) sesudah tiap blok C.3/C.4
REQ_TABEL = [
    [(":authority", "www.example.com")],
    [("cache-control", "no-cache"), (":authority", "www.example.com")],
    [("custom-key", "custom-value"), ("cache-control", "no-cache"),
     (":authority", "www.example.com")],
]
REQ_UKURAN = [57, 110, 164]

# --- C.5/C.6: rangkaian response, SETTINGS_HEADER_TABLE_SIZE=256
RESP_HEKS_TANPA = [
    "4803333032580770726976617465611d4d6f6e2c203231204f63742032303133"
    "2032303a31333a323120474d546e1768747470733a2f2f7777772e6578616d70"
    "6c652e636f6d",
    "4803333037c1c0bf",
    "88c1611d4d6f6e2c203231204f637420323031332032303a31333a323220474d"
    "54c05a04677a69707738666f6f3d4153444a4b48514b425a584f5157454f5049"
    "5541585157454f49553b206d61782d6167653d333630303b2076657273696f6e"
    "3d31",
]
RESP_HEKS_HUFFMAN = [
    "488264025885aec3771a4b6196d07abe941054d444a8200595040b8166e082a"
    "62d1bff6e919d29ad171863c78f0b97c8e9ae82ae43d3",
    "4883640effc1c0bf",
    "88c16196d07abe941054d444a8200595040b8166e084a62d1bffc05a839bd9"
    "ab77ad94e7821dd7f2e6c7b335dfdfcd5b3960d5af27087f3672c1ab270fb52"
    "91f9587316065c003ed4ee5b1063d5007",
]
RESP_HEADER = [
    [(":status", "302"), ("cache-control", "private"),
     ("date", "Mon, 21 Oct 2013 20:13:21 GMT"),
     ("location", "https://www.example.com")],
    [(":status", "307"), ("cache-control", "private"),
     ("date", "Mon, 21 Oct 2013 20:13:21 GMT"),
     ("location", "https://www.example.com")],
    [(":status", "200"), ("cache-control", "private"),
     ("date", "Mon, 21 Oct 2013 20:13:22 GMT"),
     ("location", "https://www.example.com"),
     ("content-encoding", "gzip"),
     ("set-cookie", "foo=ASDJKHQKBZXOQWEOPIUAXQWEOIU; "
      "max-age=3600; version=1")],
]
RESP_TABEL = [
    [("location", "https://www.example.com"),
     ("date", "Mon, 21 Oct 2013 20:13:21 GMT"),
     ("cache-control", "private"), (":status", "302")],
    [(":status", "307"), ("location", "https://www.example.com"),
     ("date", "Mon, 21 Oct 2013 20:13:21 GMT"),
     ("cache-control", "private")],
    [("set-cookie", "foo=ASDJKHQKBZXOQWEOPIUAXQWEOIU; "
      "max-age=3600; version=1"),
     ("content-encoding", "gzip"),
     ("date", "Mon, 21 Oct 2013 20:13:22 GMT")],
]
RESP_UKURAN = [222, 222, 215]
