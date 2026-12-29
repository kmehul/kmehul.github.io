"""Download the fonts the cards and the preview measure and embed. usage: python fonts.py"""
from pathlib import Path
from urllib.request import urlopen

BASE = "https://fonts.gstatic.com/s/"
FILES = {
    "inter": "inter/v21/UcC73FwrK3iLTeHuS_nVMrMxCp50SjIa1ZL7W0Q5nw.woff2",
    "geist": "geist/v5/gyByhwUxId8gMEwcGFWNOITd.woff2",
    "geistmono": "geistmono/v6/or3nQ6H-1_WfwkMZI_qYFrcdmhHkjko.woff2",
    "franklin": "librefranklin/v20/jizDREVItHgc8qDIbSTKq4XkRiUf2zcZiVbJ.woff2",
    "newsreader": "newsreader/v26/cY9AfjOCX1hbuyalUrK4397yjIJFJpc.woff2",
    "newsreader-i": "newsreader/v26/cY9CfjOCX1hbuyalUrK439vCjohCBJWxZA.woff2",
}
if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "fonts"
    out.mkdir(exist_ok=True)
    for name, url in FILES.items():
        (out / f"{name}.woff2").write_bytes(urlopen(BASE + url).read())
        print(name)
