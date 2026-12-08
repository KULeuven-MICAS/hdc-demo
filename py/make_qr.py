"""QR code for the slides, pointing to the demo site.  Usage: python py/make_qr.py -> img/qr_demos.png"""
from pathlib import Path

import segno

URL = "https://kuleuven-micas.github.io/hdc-demo/"
OUT = Path(__file__).resolve().parent.parent / "img" / "qr_demos.png"

qr = segno.make(URL, error="m")
qr.save(OUT, scale=24, border=2, dark="#0F2A4A", light="#FFFFFF")   # deck navy on white
print(f"saved {OUT} for {URL}")
