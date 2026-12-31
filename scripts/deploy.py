#!/usr/bin/env python3
"""Đưa trang đã duyệt lên VPS qua SSH.

  python3 scripts/deploy.py ten-trang.html ten-trang-en.html --anh ten-trang/ \\
      --may ten-ssh --thu-muc /www/wwwroot/tenmien.vn --url https://tenmien.vn

Mặc định chỉ XEM TRƯỚC: liệt kê file sẽ tạo mới và file sẽ bị ghi đè, không đổi gì trên máy chủ.
Thêm --dang để đăng thật, sau khi người dùng đã xem trang và đồng ý.

- Ghi đè thẳng, KHÔNG sao lưu bản cũ. Không xoá file nào khác trên máy chủ.
- Đăng nhập bằng SSH key hoặc tên máy trong ~/.ssh/config. Không nhận mật khẩu.
- Trang phải qua validate.py phần tĩnh mới được đăng.
"""
import argparse
import hashlib
import re
import shlex
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15"]


def ssh(may, lenh, vao=None):
    r = subprocess.run([*SSH, "--", may, lenh], stdin=vao, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"SSH báo lỗi: {(r.stderr or r.stdout).strip()[:600]}")
    return r.stdout


def bam(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("trang", nargs="+", type=Path)
    a.add_argument("--anh", type=Path, help="thư mục ảnh của trang")
    a.add_argument("--may", required=True)
    a.add_argument("--thu-muc", required=True)
    a.add_argument("--url")
    a.add_argument("--dang", action="store_true")
    a = a.parse_args()

    if a.may.startswith("-") or not re.fullmatch(r"[\w.@:-]+", a.may):
        sys.exit("Tên máy không hợp lệ.")
    goc = a.thu_muc.rstrip("/")
    if not re.fullmatch(r"/[\w./-]+", goc) or ".." in goc or goc.count("/") < 2:
        sys.exit("Thư mục phải là đường dẫn đầy đủ của website, ví dụ /www/wwwroot/tenmien.vn")

    files = []
    for t in a.trang:
        if t.suffix != ".html" or t.name.endswith(".nguon.html") or not re.fullmatch(r"[a-z0-9-]+\.html", t.name):
            sys.exit(f"{t.name}: chỉ đăng file .html đã đóng gói, tên không dấu, nối bằng gạch ngang.")
        if t.name == "index.html":
            sys.exit("Không đăng đè trang chủ index.html.")
        if subprocess.run([sys.executable, str(Path(__file__).with_name("validate.py")), str(t), "--tinh"]).returncode:
            sys.exit(f"{t.name} chưa đạt kiểm tra nên chưa đăng.")
        files.append((t, t.name))
    if a.anh:
        d = a.anh.resolve()
        if not re.fullmatch(r"[a-z0-9-]+", d.name):
            sys.exit("Tên thư mục ảnh phải không dấu, nối bằng gạch ngang.")
        for f in sorted(d.rglob("*")):
            if f.is_symlink() or f.name.startswith("."):
                continue
            if f.is_file():
                if f.suffix.lower() not in {".webp", ".avif", ".jpg", ".jpeg", ".png", ".svg", ".gif", ".mp4", ".webm", ".woff2"}:
                    print(f"Bỏ qua {f.name}: không phải ảnh, video hay phông")
                    continue
                files.append((f, f"{d.name}/{f.relative_to(d).as_posix()}"))

    q = shlex.quote
    ra = ssh(a.may, f"cd {q(goc)} && " + "; ".join(f"[ -e {q(n)} ] && echo {q(n)}" for _, n in files) + "; true")
    co = set(ra.splitlines())
    print(f"\n{a.may}:{goc}")
    for f, n in files:
        print(f"  {'GHI ĐÈ ' if n in co else 'mới    '} {n}  {f.stat().st_size / 1024:.0f} KB")
    if not a.dang:
        print("\nXEM TRƯỚC, chưa đổi gì. File ghi đè sẽ không có bản sao lưu. Người dùng đồng ý thì chạy lại với --dang.")
        return

    with tempfile.TemporaryFile() as t:
        with tarfile.open(fileobj=t, mode="w:gz") as z:
            for f, n in files:
                i = z.gettarinfo(str(f), n)
                i.mode, i.uid, i.gid, i.uname, i.gname = 0o644, 0, 0, "", ""
                with open(f, "rb") as d:
                    z.addfile(i, d)
        t.seek(0)
        # giải nén vào thư mục tạm cùng ổ đĩa rồi mới chuyển vào chỗ: ảnh trước, trang sau
        thu_tu = [n for _, n in files if "/" in n] + [n for _, n in files if "/" not in n]
        lenh = f"set -e; cd {q(goc)}; T=$(mktemp -d ./.emag-XXXXXX); trap 'rm -rf \"$T\"' EXIT; tar xzf - --no-same-owner -C \"$T\"; "
        for d in sorted({str(Path(n).parent) for n in thu_tu if "/" in n}):
            lenh += f"mkdir -p {q(d)}; chmod 755 {q(d)}; chown --reference=. {q(d)} 2>/dev/null || true; "
        for n in thu_tu:
            lenh += f"chown --reference=. \"$T\"/{q(n)} 2>/dev/null || true; mv -f \"$T\"/{q(n)} {q(n)}; "
        ssh(a.may, lenh, t)
    kq = ssh(a.may, f"cd {q(goc)} && sha256sum -- " + " ".join(q(n) for _, n in files))
    may = {x.split("  ", 1)[1]: x.split()[0] for x in kq.splitlines()}
    sai = [n for f, n in files if may.get(n) != bam(f)]
    if sai:
        sys.exit("File trên máy chủ không khớp: " + ", ".join(sai))
    print(f"\nĐã đăng {len(files)} file, nội dung trên máy chủ khớp.")
    for t in a.trang if a.url else []:
        u = f"{a.url.rstrip('/')}/{t.name}"
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}), timeout=20) as r:
                moi = hashlib.sha256(r.read()).hexdigest() == bam(t)
                print(f"{u}: {r.status}, {'đúng bản mới' if moi else 'nội dung khác bản vừa đăng, kiểm tra cache hoặc CDN'}")
        except Exception as e:
            print(f"{u}: chưa mở được ({e})")


if __name__ == "__main__":
    main()
