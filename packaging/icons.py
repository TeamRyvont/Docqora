#!/usr/bin/env python3
"""Regenerate every app icon from assets/app-icon/docqora.svg. Needs resvg (cargo install resvg)."""
import pathlib, shutil, struct, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIR = ROOT / "assets/app-icon"
SVG = DIR / "docqora.svg"
ID = "com.ryvont.docqora"


def render(src, size, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["resvg", "-w", str(size), "-h", str(size), str(src), str(dst)], check=True)
    return dst.read_bytes()


with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    # macOS icons sit on Apple's grid: an 824/1024 body with a transparent margin.
    mac = tmp / "mac.svg"
    mac.write_text(SVG.read_text(encoding="utf-8").replace('viewBox="0 0 512 512"', 'viewBox="-62.136 -62.136 636.272 636.272"'), encoding="utf-8")
    render(SVG, 1024, DIR / "docqora-1024.png")
    render(mac, 512, DIR / "docqora-macos-512.png")
    for s in (16, 24, 32, 48, 64, 128, 256, 512):
        render(SVG, s, DIR / f"hicolor/{s}x{s}/apps/{ID}.png")
    (DIR / "hicolor/scalable/apps").mkdir(parents=True, exist_ok=True)
    shutil.copy(SVG, DIR / f"hicolor/scalable/apps/{ID}.svg")
    sizes = (16, 20, 24, 32, 40, 48, 64, 128, 256)
    pngs = [render(SVG, s, tmp / f"i{s}.png") for s in sizes]
    at, head, body = 6 + 16 * len(pngs), struct.pack("<3H", 0, 1, len(pngs)), b""
    for s, p in zip(sizes, pngs):
        head += struct.pack("<4B2H2I", s % 256, s % 256, 0, 0, 1, 32, len(p), at + len(body))
        body += p
    (DIR / "docqora.ico").write_bytes(head + body)
    slots = ((b"icp4", 16), (b"icp5", 32), (b"icp6", 64), (b"ic07", 128), (b"ic08", 256), (b"ic09", 512), (b"ic10", 1024), (b"ic11", 32), (b"ic12", 64), (b"ic13", 256), (b"ic14", 512))
    icns = b"".join(t + struct.pack(">I", len(p) + 8) + p for t, s in slots for p in [render(mac, s, tmp / f"m{s}.png")])
    (DIR / "docqora.icns").write_bytes(b"icns" + struct.pack(">I", len(icns) + 8) + icns)
