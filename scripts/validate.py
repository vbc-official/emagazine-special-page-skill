#!/usr/bin/env python3
"""Kiểm tra trang đặc biệt e-magazine.

  python3 scripts/validate.py                             kiểm tra templates/special-page.html
  python3 scripts/validate.py trang.html                  kiểm tra một trang đã làm
  python3 scripts/validate.py nguon.html --dong-goi trang.html
                                                          bỏ module thừa, xuất trang, rồi kiểm tra
  python3 scripts/validate.py trang.html --so so-du-kien.csv
                                                          đối chiếu số liệu, câu trích, ảnh với sổ dữ kiện
  python3 scripts/validate.py trang.html --ban-en trang-en.html
                                                          so bản tiếng Anh với bản tiếng Việt
  python3 scripts/validate.py --mau anh1.jpg anh2.jpg     rút bảng màu từ ảnh thật

--tinh        chỉ kiểm tra tĩnh, không mở trình duyệt
--anh THUMUC  nơi lưu ảnh chụp (mặc định: kiem-tra)

Phần tĩnh chỉ cần Python 3.9 trở lên. Phần trình duyệt cần: pip install playwright pillow; playwright install chromium
Mã thoát 0 là đạt, 1 là còn lỗi.
"""
import argparse
import csv
import html
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from html.parser import HTMLParser
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
MAU = GOC / "templates" / "special-page.html"

TUONG_TAC = {"sosanh", "moc", "den", "kinh", "bang", "giaiphau", "dem", "bieudo", "giasach", "chon"}
CAM = r"wikipedia|wikimedia|wiktionary|wikidata|wikiwand|fandom\.com|vietgiaitri|blogspot|wordpress\.com|medium\.com|substack|tumblr|pinterest|reddit|quora|baike\.baidu|\bwiki\b|openstreetmap|creative ?commons|\bCC[ -]BY\b"
DOC_THEM = r"đọc thêm|đọc tiếp|xem thêm|bài liên quan|tin liên quan|có thể bạn quan tâm|read more|related (?:articles|stories)|further reading"
# Dấu vân tay sáu trang tham khảo: dùng lại là chép
TRANG_MAU = {
    "duc-anh-pham": ("F0B32C DB9A18 0E5546 083A30 B93A26 8E2818 FFF3D6 14418B", {"Bungee"}),
    "hanh-chinh": ("2A2A7E 17174F EE1C25 C8101A EEF0FB 1A1A4A 55558A", {"Saira", "IBM Plex Sans"}),
    "bao-chi": ("2A2670 1B1850 E21F22 C9151A F6EA1F ECEBFA 55527F", {"Archivo", "Newsreader"}),
    "dao-duy-anh": ("14302A 0D221D EEF0E9 F4EEDC B4321F D8B871 4B5751 C3CAC0", {"Noto Serif Display", "Noto Serif", "Be Vietnam Pro"}),
    "nhin-lai-2026": ("F7F4EE EEE9E0 171614 C5A46D 967443 7A5B30 D8D1C5", {"Playfair Display", "Noto Serif", "Be Vietnam Pro"}),
}
RONG_TUECH = set("area base br col embed hr img input link meta source track wbr".split())


class Nut:
    def __init__(s, ten, tt=None, cha=None):
        s.ten, s.tt, s.cha, s.con = ten, tt or {}, cha, []

    def di(s):
        for c in s.con:
            if isinstance(c, Nut):
                yield c
                yield from c.di()

    def tim(s, *ten):
        return [n for n in s.di() if n.ten in ten]

    def len_(s, dk):
        n = s.cha
        while n:
            if dk(n):
                return n
            n = n.cha

    def chu(s):
        return re.sub(r"\s+", " ", "".join(c if isinstance(c, str) else ("" if c.ten in ("script", "style", "svg") else (" " if c.ten == "br" else "") + c.chu()) for c in s.con)).strip()


def chu_tach(n, bo=None):
    """Chữ của trang, các phần tử cách nhau bằng dấu cách để số không dính vào nhau."""
    if n is bo or n.ten in ("script", "style", "svg"):
        return ""
    return re.sub(r"\s+", " ", " ".join(c if isinstance(c, str) else chu_tach(c, bo) for c in n.con)).strip()


class Cay(HTMLParser):
    def __init__(s, h):
        super().__init__()
        s.goc = s.nay = Nut("#")
        s.feed(h)

    def handle_starttag(s, t, a):
        n = Nut(t, {k: v or "" for k, v in a}, s.nay)
        s.nay.con.append(n)
        if t not in RONG_TUECH:
            s.nay = n

    def handle_startendtag(s, t, a):
        s.nay.con.append(Nut(t, {k: v or "" for k, v in a}, s.nay))

    def handle_endtag(s, t):
        n = s.nay
        while n and n.ten != t:
            n = n.cha
        if n and n.cha:
            s.nay = n.cha

    def handle_data(s, d):
        s.nay.con.append(d)


def co_dau(s):
    return "đ" in s.lower() or any(unicodedata.combining(c) for c in unicodedata.normalize("NFD", s))


def viet_hoa_tung_chu(s, en):
    tu = [t for t in re.findall(r"[^\W\d_]+", s) if not (len(t) > 1 and t.isupper())]
    if en:
        tu = [t for t in tu if len(t) > 3]
    return len(tu) >= (4 if en else 5) and all(t[0].isupper() for t in tu)


def module_dung(h):
    return {n for m in re.findall(r'data-em="([^"]+)"', h) for n in m.split()}


def tach_module(khoi):
    return re.split(r"/\*@module (\w+)\*/", khoi)


def dong_goi(h):
    """Bỏ module không dùng khỏi phần thư viện CSS và JS."""
    dung = module_dung(re.sub(r"<(script|style)\b.*?</\1>", "", h, flags=re.S))
    if dung & {"moc", "giaiphau", "giasach", "bieudo"}:
        dung.add("chon")

    def loc(m):
        p = tach_module(m[1])
        return "\n".join(p[i + 1].strip() for i in range(1, len(p), 2) if p[i] in dung | {"loi", "cuoi"})

    h = re.sub(r"<!-- KHUNG KỸ THUẬT.*?-->\n?|<!-- 5 đến 8 chương.*?-->\n?|/\* ==== THƯ VIỆN.*?==== \*/\n?", "", h, flags=re.S)
    return re.sub(r"(/\*@module loi\*/.*?)/\*@het\*/", loc, h, flags=re.S)


def co_module(js):
    ten = set(re.findall(r"EM\.reg\('(\w+)'", js))
    m = re.search(r"\[('chon'[^\]]*)\]\.forEach\(function\(ten\)", js)
    return ten | set(re.findall(r"'(\w+)'", m[1]) if m else [])


def kiem_js(h, loi):
    if not shutil.which("node"):
        return
    for i, js in enumerate(re.findall(r"<script(?![^>]*(?:src=|ld\+json))[^>]*>(.*?)</script>", h, re.S), 1):
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(js)
        r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        Path(f.name).unlink()
        if r.returncode:
            loi.append(f"script thứ {i} sai cú pháp: {r.stderr.strip().splitlines()[-3:]}")


def kiem_template(h):
    loi, canh = [], []
    for c in "TIEU_DE MO_TA URL TEN_TRANG ANH_CHIA_SE PHONG NEN MUC NHAN PHONG_TIT PHONG_CHU NGON_NGU HREFLANG NUT_NGON_NGU MENU CAC_CHUONG DANH_SACH_NGUON".split():
        if "{{" + c + "}}" not in h:
            loi.append(f"thiếu chỗ điền {{{{{c}}}}}")
    if h.count("/*@het*/") != 2:
        loi.append("phải có đúng hai dấu /*@het*/ kết thúc thư viện CSS và JS")
    thieu = TUONG_TAC - co_module(h)
    if thieu:
        loi.append("thư viện thiếu tương tác: " + ", ".join(sorted(thieu)))
    if re.search(r"@import|<script[^>]+src=", h):
        loi.append("khung không được nạp script ngoài")
    for x in ('id="nguon-tham-khao"', "prefers-reduced-motion", 'class="em-fx"', "<main", "application/ld+json"):
        if x not in h:
            loi.append(f"thiếu {x}")
    than = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", "", h, flags=re.S)
    if than.count("data-em=") or "data-chuong" in than:
        loi.append("khung không được chứa chương dựng sẵn: mỗi trang phải có bố cục riêng")
    kiem_js(h, loi)
    return loi, canh


def kiem_trang(h):
    loi, canh = [], []
    g = Cay(h).goc
    main = next(iter(g.tim("main")), None)
    if not main:
        return ["thiếu <main>"], canh
    con = sorted(set(re.findall(r"\{\{[A-Z_]+\}\}", h)))
    if con:
        loi.append("còn chỗ chưa điền: " + ", ".join(con))
    if re.search(r"lorem ipsum", h, re.I):
        loi.append("còn chữ giả lorem ipsum")

    # Chương và tương tác
    ch = [n for n in main.di() if "data-chuong" in n.tt]
    if not 5 <= len(ch) <= 8:
        loi.append(f"có {len(ch)} chương (data-chuong), cần 5 đến 8")
    ids = [n.tt.get("id") for n in ch]
    if None in ids or len(set(ids)) < len(ids):
        loi.append("mỗi chương cần một id riêng")
    dung = {m for n in main.di() for m in n.tt.get("data-em", "").split()}
    tt = dung & TUONG_TAC
    if not 3 <= len(tt) <= 5:
        loi.append(f"có {len(tt)} loại tương tác ({', '.join(sorted(tt)) or 'chưa có'}), cần 3 đến 5")
    la = dung - co_module(h)
    if la:
        loi.append("data-em không có trong thư viện nhúng: " + ", ".join(sorted(la)))

    # Ảnh và nguồn ảnh
    for i in main.tim("img", "video"):
        ten = (i.tt.get("src") or i.tt.get("poster", ""))[-50:]
        if "data-logo" in i.tt:
            continue
        f = i.len_(lambda n: n.ten == "figure")
        cap = " ".join(c.chu() for c in f.tim("figcaption")) if f else ""
        m = re.search(r"(?:Ảnh|Hình dựng|Video|Photo|Image|Illustration)[^:]{0,30}:\s*(\S.{1,})", cap)
        if not m:
            loi.append(f"thiếu credit dưới ảnh (figure > figcaption \"Ảnh: ...\"): {ten}")
        elif re.match(r"(internet|sưu tầm|st\b|facebook|google|không rõ|unknown|nguồn mở|tư liệu\W*$)", m[1], re.I):
            loi.append(f"credit không xác định được chủ ảnh ({m[1][:40]}): {ten}")
        if i.ten == "img" and not i.tt.get("alt", "").strip():
            loi.append(f"ảnh thiếu alt: {ten}")

    # Nguồn tham khảo
    ng = next((n for n in main.di() if n.tt.get("id") == "nguon-tham-khao"), None)
    muc = [x.chu() for x in ng.tim("li")] if ng else []
    if not [x for x in muc if x]:
        loi.append('thiếu mục Nguồn tham khảo (id="nguon-tham-khao") có danh sách cơ quan đã dùng')
    if re.search(CAM, html.unescape(re.sub(r"<(script|style)\b.*?</\1>", "", h, flags=re.S)), re.I):
        for x in sorted({m[0] for m in re.finditer(CAM, html.unescape(h), re.I)})[:6]:
            loi.append(f"nguồn bị cấm (wiki, nguồn mở, blog, mạng ảnh): {x}")

    # Link và đọc thêm
    for a in main.tim("a"):
        u = a.tt.get("href", "")
        if not re.match(r"#|tel:|mailto:", u) and "data-chinh-thuc" not in a.tt:
            loi.append(f"có link ra ngoài trong thân bài: {u[:80]}")
    m = re.search(DOC_THEM, main.chu(), re.I)
    if m:
        loi.append(f"có mục dẫn bài khác: \"{m[0]}\"")

    # Tiêu đề
    en = g.tim("html") and g.tim("html")[0].tt.get("lang", "").startswith("en")
    if len(g.tim("h1")) != 1:
        loi.append(f"có {len(g.tim('h1'))} thẻ h1, cần đúng 1")
    for t in g.tim("title", "h1", "h2", "h3"):
        if t.chu() and "data-ten-rieng" not in t.tt and viet_hoa_tung_chu(t.chu(), en):
            loi.append(f"tiêu đề Viết Hoa Từng Chữ: \"{t.chu()[:60]}\" (nếu toàn tên riêng, thêm data-ten-rieng)")
    if en:
        sai = sorted({w for w in re.findall(r"[^\W\d_]+", main.chu()) if "đ" in w.lower() or re.search("[ăâơưĂÂƠƯẠ-ỹ]", w)})
        if sai:
            loi.append("bản tiếng Anh còn tên tiếng Việt có dấu: " + ", ".join(sai[:8]))
    cu = 0
    for t in main.tim("h1", "h2", "h3", "h4"):
        b = int(t.ten[1])
        if cu and b > cu + 1:
            canh.append(f"nhảy cấp tiêu đề ở {t.ten}: {t.chu()[:40]}")
        cu = b

    # Không chép trang mẫu
    hexa = {x.upper() for x in re.findall(r"#([0-9a-fA-F]{6})\b", h)}
    phong = {x.replace("+", " ") for x in re.findall(r"family=([^:&\"']+)", h)}
    for ten, (mau, chu) in TRANG_MAU.items():
        if len(hexa & set(mau.split())) >= 3:
            loi.append(f"dùng lại bảng màu của trang mẫu {ten}")
        if len(chu) > 1 and chu <= phong:
            loi.append(f"dùng lại bộ phông của trang mẫu {ten}: {', '.join(sorted(chu))}")

    for mau, noi in ((r'name="description"', "mô tả"), (r'rel="canonical"', "canonical"), (r'property="og:image"', "og:image"), (r"prefers-reduced-motion", "xử lý giảm chuyển động")):
        if not re.search(mau, h):
            loi.append(f"thiếu {noi}")
    kiem_js(h, loi)
    return loi, canh


def gon(s):
    return re.sub(r"\W+", " ", unicodedata.normalize("NFC", html.unescape(s))).strip().lower()


def lay_so(s):
    """Các con số từ hai chữ số trở lên, bỏ dấu phân cách hàng nghìn."""
    s = re.sub(r"(?<=\d)[.,](?=\d{3}(?!\d))", "", s)
    return {x for x in re.findall(r"\d+(?:[.,]\d+)?", s) if len(re.sub(r"\D", "", x)) > 1}


COT = ["loai", "noi_dung", "co_quan", "url", "ngay_dang", "ngay_xem", "doi_chieu", "trang_thai"]


def kiem_so(h, so):
    loi, canh = [], []
    with open(so, encoding="utf-8-sig", newline="") as f:
        d = csv.DictReader(f)
        thieu = [c for c in COT if c not in (d.fieldnames or [])]
        if thieu:
            return [f"sổ dữ kiện thiếu cột: {', '.join(thieu)}"], canh
        hang = [(i, {k: (v or "").strip() for k, v in x.items() if isinstance(k, str) and not isinstance(v, list)}) for i, x in enumerate(d, 2)]
    hang = [(i, x) for i, x in hang if any(x.values())]
    main = next(iter(Cay(h).goc.tim("main")), None)
    if not main or not hang:
        return ["sổ dữ kiện trống hoặc trang thiếu <main>"], canh
    ng = next((n for n in main.di() if n.tt.get("id") == "nguon-tham-khao"), None)
    muc = gon(ng.chu()) if ng else ""
    for i, x in hang:
        if x["trang_thai"] == "bo":
            continue
        if not x["co_quan"]:
            loi.append(f"sổ dòng {i}: thiếu cơ quan")
        elif x["loai"] != "anh" and gon(x["co_quan"]) not in muc:
            loi.append(f"sổ dòng {i}: {x['co_quan']} chưa có trong Nguồn tham khảo")
        if re.search(CAM, x["co_quan"] + " " + x["url"] + " " + x["doi_chieu"], re.I):
            loi.append(f"sổ dòng {i}: nguồn bị cấm")
        if x["trang_thai"] != "da_duyet":
            canh.append(f"sổ dòng {i} chưa duyệt: {x['noi_dung'][:60]}")
        if x["loai"] in ("so", "ngay") and not x["doi_chieu"]:
            canh.append(f"sổ dòng {i} chưa có nguồn đối chiếu: {x['noi_dung'][:60]}")
    con = [x for _, x in hang if x["trang_thai"] != "bo"]
    kho_so = set().union(*(lay_so(x["noi_dung"]) for x in con))
    kho_trich = gon(" | ".join(x["noi_dung"] for x in con if x["loai"] == "trich"))
    than = chu_tach(main, ng)
    la = sorted(lay_so(than) - kho_so, key=lambda x: (len(x), x))
    if la:
        canh.append("số trên trang chưa có trong sổ: " + ", ".join(la[:20]))
    for q in re.findall(r"[“\"]([^”\"]{25,})[”\"]", than):
        if gon(q) not in kho_trich:
            loi.append(f"câu trích chưa có trong sổ: “{q[:60]}”")
    chu_anh = {gon(x["co_quan"]) for x in con if x["loai"] == "anh"}
    for c in main.tim("figcaption"):
        m = re.search(r"(?:Ảnh|Photo)[^:]{0,30}:\s*(.+)", c.chu())
        if m and not any(a and a in gon(m[1]) for a in chu_anh):
            loi.append(f"chủ ảnh chưa có trong sổ: {m[1][:60]}")
    return loi, canh


def kiem_cap(vi, en):
    loi, canh = [], []
    a, b = Cay(vi).goc, Cay(en).goc
    if not (b.tim("html") and b.tim("html")[0].tt.get("lang", "").startswith("en")):
        loi.append('bản tiếng Anh phải có <html lang="en">')
    lay = lambda g, t: [n.tt[t] for m in g.tim("main") for n in m.di() if t in n.tt]
    chuong = lambda g: [n.tt.get("id") for m in g.tim("main") for n in m.di() if "data-chuong" in n.tt]
    if chuong(a) != chuong(b):
        loi.append(f"hai bản lệch chương: {chuong(a)} và {chuong(b)}")
    if lay(a, "data-em") != lay(b, "data-em"):
        loi.append("hai bản lệch tương tác hoặc hiệu ứng")
    if [x for x in lay(a, "src")] != [x for x in lay(b, "src")]:
        loi.append("hai bản dùng ảnh khác nhau")
    if [x for x in lay(a, "data-so") + lay(a, "data-gt")] != [x for x in lay(b, "data-so") + lay(b, "data-gt")]:
        loi.append("hai bản lệch số liệu ở phần đếm số hoặc biểu đồ")
    for ten, g in (("tiếng Việt", a), ("tiếng Anh", b)):
        hl = {n.tt.get("hreflang") for n in g.tim("link")}
        if not {"vi", "en"} <= hl:
            loi.append(f"bản {ten} thiếu link hreflang vi và en")
        if not [n for h_ in g.tim("header") for n in h_.tim("a") if n.tt.get("hreflang")]:
            loi.append(f"bản {ten} thiếu nút đổi ngôn ngữ trên đầu trang")
    return loi, canh


DO = r"""() => {
  const ra = {tran: 0, nho: [], tuongphan: [], anh: []}, W = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > W + 1) ra.tran = document.documentElement.scrollWidth;
  const ten = e => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().split(/\s+/).join('.') : '');
  const doc = s => { const m = s.match(/[\d.]+/g); if (!m || !/^rgba?\(/.test(s)) return null; const v = m.map(Number); return [v[0], v[1], v[2], v.length > 3 ? v[3] : 1]; };
  const L = c => { const f = c.slice(0, 3).map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * f[0] + .7152 * f[1] + .0722 * f[2]; };
  const nen = e => { for (; e; e = e.parentElement) { const s = getComputedStyle(e); if (s.backgroundImage !== 'none') return null; const c = doc(s.backgroundColor); if (!c) return null; if (c[3] > .98) return c; if (c[3] > 0 || s.position === 'absolute' || s.position === 'fixed') return null; } return [255, 255, 255, 1]; };
  const di = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), thay = new Set();
  while (di.nextNode()) {
    const e = di.currentNode.parentElement;
    if (!di.currentNode.data.trim() || thay.has(e) || e.closest('script,style,noscript,[hidden],[aria-hidden=true],svg,.bo,dialog:not([open])')) continue;
    thay.add(e);
    const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    if (!r.width || !r.height) continue;
    const co = parseFloat(s.fontSize), chu = di.currentNode.data.trim().slice(0, 40);
    if (co < 13.5) ra.nho.push(ten(e) + ' ' + co + 'px: ' + chu);
    const c = doc(s.color), n = nen(e);
    if (c && n && c[3] > .98) { const a = L(c), b = L(n), k = (Math.max(a, b) + .05) / (Math.min(a, b) + .05); if (k < (co >= 24 || (co >= 18.6 && +s.fontWeight >= 700) ? 3 : 4.5)) ra.tuongphan.push(ten(e) + ' ' + k.toFixed(1) + ':1: ' + chu); }
  }
  for (const i of document.images) if (i.complete && !i.naturalWidth && i.getAttribute('src')) ra.anh.push(i.src.slice(-70));
  return ra;
}"""
AN = "() => [...document.querySelectorAll('.rv')].filter(e => e.getClientRects().length && (!e.classList.contains('in') && document.documentElement.classList.contains('fx') || +getComputedStyle(e).opacity < .5)).map(e => e.textContent.trim().slice(0, 50) || e.tagName)"
MUOT = """async () => { const f = []; let y = 0, p = performance.now(); const H = document.documentElement.scrollHeight - innerHeight;
  await new Promise(k => { (function s(t) { f.push(t - p); p = t; y += 30; scrollTo({top: y, behavior: 'instant'}); y < H && f.length < 900 ? requestAnimationFrame(s) : k(); })(p); });
  f.sort((a, b) => a - b); return f[f.length * .95 | 0]; }"""


def kiem_trinh_duyet(duong, thu_muc):
    from playwright.sync_api import sync_playwright

    loi, canh = [], []
    url = Path(duong).resolve().as_uri()
    thu_muc.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            exe = next((x for x in map(shutil.which, ("google-chrome", "chromium", "chromium-browser")) if x), None)
            if not exe:
                raise
            b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        for rong, cao in ((1440, 900), (390, 844)):
            c = b.new_context(viewport={"width": rong, "height": cao}, has_touch=rong < 500, reduced_motion="no-preference")
            t = c.new_page()
            t.on("pageerror", lambda e, r=rong: loi.append(f"[{r}] lỗi JavaScript: {e}"))
            t.on("console", lambda m, r=rong: loi.append(f"[{r}] console: {m.text[:160]}") if m.type == "error" and m.text.startswith("EM ") else None)
            t.goto(url, wait_until="load", timeout=60000)
            t.wait_for_timeout(1800)
            H, y, hinh = t.evaluate("document.documentElement.scrollHeight"), 0, []
            while True:
                t.evaluate("y => scrollTo({top: y, behavior: 'instant'})", y)
                t.wait_for_timeout(900)
                f = thu_muc / f"{rong}-{len(hinh):02d}.png"
                t.screenshot(path=str(f))
                hinh.append(f)
                if y >= H - cao or len(hinh) >= 40:
                    break
                y = min(y + int(cao * .8), H - cao)
            t.wait_for_timeout(1300)
            kq = t.evaluate(DO)
            if kq["tran"]:
                loi.append(f"[{rong}] tràn ngang: trang rộng {kq['tran']}px")
            loi += [f"[{rong}] tương phản thấp: {x}" for x in kq["tuongphan"][:12]]
            loi += [f"[{rong}] còn ẩn sau khi cuộn qua: {x}" for x in t.evaluate(AN)[:12]]
            canh += [f"[{rong}] chữ nhỏ: {x}" for x in kq["nho"][:8]]
            if rong > 500:
                loi += [f"ảnh không tải được: {x}" for x in kq["anh"]]
                p95 = t.evaluate(MUOT)
                if p95 > 34:
                    canh.append(f"cuộn chưa mượt: 5% khung hình chậm hơn {p95:.0f}ms")
            ghep(hinh, thu_muc / f"tong-{rong}.jpg", *((4, 480) if rong > 500 else (8, 240)))
            c.close()
        for ten, file, opt in (("giảm chuyển động", "tinh.png", {"reduced_motion": "reduce"}), ("tắt JavaScript", "khong-js.png", {"java_script_enabled": False})):
            c = b.new_context(viewport={"width": 1440, "height": 900}, **opt)
            t = c.new_page()
            t.goto(url, wait_until="load", timeout=60000)
            t.wait_for_timeout(800)
            t.screenshot(path=str(thu_muc / file), full_page=True)
            if "reduced_motion" in opt:
                loi += [f"[{ten}] còn ẩn: {x}" for x in t.evaluate(AN)[:8]]
            c.close()
        b.close()
    print(f"Ảnh để tự xem lại: {thu_muc}/tong-1440.jpg, tong-390.jpg, tinh.png, khong-js.png")
    return loi, canh


def ghep(files, ra, cot, rong):
    from PIL import Image

    ims = [Image.open(f).convert("RGB") for f in files]
    cao = int(ims[0].height * rong / ims[0].width)
    n = Image.new("RGB", (cot * rong, -(-len(ims) // cot) * cao), "white")
    for i, im in enumerate(ims):
        n.paste(im.resize((rong, cao)), (i % cot * rong, i // cot * cao))
    n.save(ra, quality=82)
    for f in files:
        f.unlink()


def rut_mau(files):
    from PIL import Image

    tong = Image.new("RGB", (220 * len(files), 220))
    for i, f in enumerate(files):
        tong.paste(Image.open(f).convert("RGB").resize((220, 220)), (i * 220, 0))
    q = tong.quantize(colors=14, method=Image.Quantize.MEDIANCUT, kmeans=2)
    bang, tong_px = q.getpalette(), tong.width * tong.height
    print("Màu trong ảnh, từ nhiều tới ít. Cột đậm: màu càng rực càng hợp làm màu nhấn.")
    for n, i in sorted(q.getcolors(), reverse=True):
        r, g, b = bang[i * 3:i * 3 + 3]
        sang, dam = (.2126 * r + .7152 * g + .0722 * b) / 255, (max(r, g, b) - min(r, g, b)) / max(max(r, g, b), 1)
        print(f"  #{r:02X}{g:02X}{b:02X}  chiếm {n / tong_px:5.1%}  sáng {sang:.2f}  đậm {dam:.2f}")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("trang", nargs="?", type=Path)
    a.add_argument("--dong-goi", type=Path, metavar="RA")
    a.add_argument("--mau", nargs="+", type=Path, metavar="ANH")
    a.add_argument("--so", type=Path, metavar="CSV")
    a.add_argument("--ban-en", type=Path, metavar="TRANG_EN")
    a.add_argument("--tinh", action="store_true")
    a.add_argument("--anh", type=Path, default=Path("kiem-tra"))
    a = a.parse_args()
    if a.mau:
        return rut_mau(a.mau)
    trang = a.trang or MAU
    h = trang.read_text(encoding="utf-8")
    la_mau = trang.resolve() == MAU.resolve()
    if a.dong_goi:
        if la_mau or a.dong_goi.resolve() == trang.resolve():
            sys.exit("Cần file nguồn riêng, và file ra khác file nguồn.")
        h = dong_goi(h)
        a.dong_goi.write_text(h, encoding="utf-8")
        trang = a.dong_goi
        print(f"Đã xuất {trang} ({len(h.encode()) / 1024:.0f} KB)")
    loi, canh = kiem_template(h) if la_mau else kiem_trang(h)
    if a.so and not la_mau:
        l, c = kiem_so(h, a.so)
        loi, canh = loi + l, canh + c
    if a.ban_en and not la_mau:
        he = a.ban_en.read_text(encoding="utf-8")
        l, c = kiem_trang(he)
        l2, c2 = kiem_cap(h, he)
        loi, canh = loi + ["(bản Anh) " + x for x in l] + l2, canh + ["(bản Anh) " + x for x in c] + c2
    if not la_mau and not a.tinh:
        try:
            l, c = kiem_trinh_duyet(trang, a.anh)
            loi, canh = loi + l, canh + c
        except ImportError:
            loi.append("chưa cài Playwright nên chưa kiểm tra trên trình duyệt (pip install playwright pillow), hoặc chạy với --tinh")
    for x in loi:
        print("LỖI       ", x)
    for x in canh:
        print("CẢNH BÁO  ", x)
    print(f"{'ĐẠT' if not loi else 'CHƯA ĐẠT'}: {trang.name}, {len(loi)} lỗi, {len(canh)} cảnh báo")
    sys.exit(bool(loi))


if __name__ == "__main__":
    main()
