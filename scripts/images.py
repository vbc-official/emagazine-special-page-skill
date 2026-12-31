#!/usr/bin/env python3
"""Xử lý ảnh cho trang đặc biệt.

  python3 scripts/images.py toi-uu anh-goc/ --ra ten-trang/      xuất WebP nhiều cỡ, xoá dữ liệu vị trí trong ảnh
  python3 scripts/images.py chia-se ten-trang.html --ra ten-trang/
                                                                 chụp màn mở đầu thành chia-se.jpg (1200x630)
                                                                 và story.jpg (1080x1920)
Cần: pip install pillow playwright; playwright install chromium
"""
import argparse
import re
import shutil
import sys
import unicodedata
from pathlib import Path

DUOI = {".jpg", ".jpeg", ".png", ".webp", ".avif", ".tif", ".tiff"}


def ten_gon(s):
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "anh"


def toi_uu(a):
    from PIL import Image, ImageOps

    files = []
    for x in a.vao:
        files += sorted(f for f in x.rglob("*") if f.suffix.lower() in DUOI) if x.is_dir() else [x]
    if not files:
        sys.exit("Không thấy ảnh nào.")
    a.ra.mkdir(parents=True, exist_ok=True)
    dung, tong = set(), 0
    for f in files:
        try:
            im = ImageOps.exif_transpose(Image.open(f))
        except Exception as e:
            print(f"BỎ QUA {f.name}: không mở được ({e})")
            continue
        im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
        goc = ten = ten_gon(f.stem)
        i = 2
        while ten in dung:
            ten, i = f"{goc}-{i}", i + 1
        dung.add(ten)
        W, H = im.size
        co = [c for c in a.co if c < W] + ([W] if W <= max(a.co) else [])
        co = sorted(set(co)) or [W]
        if len(co) > 1 and co[-1] - co[-2] < 120:
            co.pop(-2)
        bo = []
        for c in co:
            ra = a.ra / f"{ten}-{c}.webp"
            (im if c == W else im.resize((c, round(H * c / W)), Image.Resampling.LANCZOS)).save(ra, "WEBP", quality=a.chat_luong, method=6)
            tong += ra.stat().st_size
            bo.append((ra.name, c))
        kho = "tràn màn được" if W >= 2000 else "tràn màn tạm được, dễ mềm trên màn lớn" if W >= 1400 else "KHÔNG đặt tràn màn, tối đa nửa trang" if W >= 700 else "NHỎ, chỉ làm hình phụ"
        giua = min(bo, key=lambda b: abs(b[1] - 1600))
        print(f"\n{f.name}  {W}x{H}: {kho}")
        print(f'  <img src="{a.ra.name}/{giua[0]}" srcset="' + ", ".join(f"{a.ra.name}/{n} {c}w" for n, c in bo) + f'" sizes="100vw" width="{giua[1]}" height="{round(H * giua[1] / W)}" alt="" loading="lazy" decoding="async">')
    print(f"\n{len(dung)} ảnh, tổng {tong / 1e6:.1f} MB trong {a.ra}/. Điền alt và credit cho từng ảnh, chỉnh sizes theo bố cục.")


def chia_se(a):
    from playwright.sync_api import sync_playwright

    a.ra.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            exe = next((x for x in map(shutil.which, ("google-chrome", "chromium", "chromium-browser")) if x), None)
            if not exe:
                raise
            b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        for ten, w, h, r in (("chia-se.jpg", 1200, 630, 1), ("story.jpg", 540, 960, 2)):
            t = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=r, reduced_motion="no-preference").new_page()
            t.goto(a.trang.resolve().as_uri(), wait_until="load", timeout=60000)
            t.evaluate("k => document.documentElement.classList.add('chup', k)", ten.split(".")[0])
            t.evaluate("document.fonts.ready.then(() => 1)")
            t.wait_for_timeout(a.cho)
            t.screenshot(path=str(a.ra / ten), type="jpeg", quality=88)
            print(f"{a.ra / ten}: {w * r}x{h * r}")
        b.close()
    print("Mở cả hai ảnh ra xem. Chữ bị cắt thì sắp lại bằng CSS .chup.chia-se và .chup.story rồi chụp lại.")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="lenh", required=True)
    t = s.add_parser("toi-uu")
    t.add_argument("vao", nargs="+", type=Path)
    t.add_argument("--ra", type=Path, required=True)
    t.add_argument("--co", nargs="+", type=int, default=[800, 1600, 2400])
    t.add_argument("--chat-luong", type=int, default=82)
    c = s.add_parser("chia-se")
    c.add_argument("trang", type=Path)
    c.add_argument("--ra", type=Path, required=True)
    c.add_argument("--cho", type=int, default=4000, help="mili giây chờ màn mở đầu chạy xong")
    a = a.parse_args()
    toi_uu(a) if a.lenh == "toi-uu" else chia_se(a)


if __name__ == "__main__":
    main()
