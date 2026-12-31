# E-magazine special page skill

Skill thiết kế trang đặc biệt e-magazine động cho báo và tạp chí, mọi chủ đề. Đưa vài dòng yêu cầu, nội dung thô, bộ ảnh hoặc link một trang báo, skill tự tìm ẩn dụ thị giác, chọn màu, phông, chia chương, vẽ đồ hoạ, gắn tương tác và xuất một file HTML.

*A skill for bespoke, animated e-magazine special pages. Give it a short request, raw text, photos or a news page; it designs a page around that one story.*

## Câu lệnh mẫu

- "Làm trang đặc biệt từ bài viết này"
- "Làm e-magazine chân dung nghệ nhân gốm, ảnh tôi gửi kèm"
- "Làm trang lịch sử 60 năm của trường, có so sánh ảnh xưa và nay"
- "Làm trang nhìn lại 2026 của câu lạc bộ"

## Skill bảo đảm

- Mỗi trang một ẩn dụ, bảng màu, bộ phông và nhịp chương riêng, không dùng khuôn chung
- 5 đến 8 chương, 3 đến 5 loại tương tác sinh ra từ nội dung
- Bốn kiểu trang: chân dung, thương hiệu, lịch sử tổ chức, nhìn lại năm
- Nguồn từ báo chí chính thống, hãng thông tấn, cơ quan nhà nước, ban tổ chức, trang chính thức. Không dùng wiki, nguồn mở, blog
- Credit dưới từng ảnh, mục Nguồn tham khảo cuối trang
- Bản tiếng Anh cùng thiết kế, tên riêng không dấu, có nút đổi ngôn ngữ
- Sổ dữ kiện ghi từng số liệu, câu trích, ảnh lấy từ đâu để biên tập viên duyệt
- Đọc được khi tắt JavaScript và khi máy đặt giảm chuyển động

## Cấu trúc

| File | Nội dung |
| --- | --- |
| `SKILL.md` | Luật và quy trình |
| `skill.yaml` | Thông tin skill |
| `references/page-types.md` | Bốn kiểu trang, cách tìm ẩn dụ, nhịp chương, màu, phông |
| `references/modules.md` | Tương tác, hiệu ứng, vẽ đồ hoạ, luật để mượt |
| `templates/special-page.html` | Khung kỹ thuật và thư viện hiệu ứng, không có bố cục dựng sẵn |
| `templates/fact-ledger.csv` | Mẫu sổ dữ kiện |
| `scripts/validate.py` | Kiểm tra template và trang, đối chiếu sổ dữ kiện, so hai bản Việt Anh, đóng gói, rút màu từ ảnh |
| `scripts/images.py` | Tối ưu ảnh, làm ảnh chia sẻ 1200×630 và Story 1080×1920 |
| `scripts/deploy.py` | Đăng lên VPS qua SSH sau khi duyệt. Ghi đè thẳng, không sao lưu bản cũ |

## Cài đặt

```bash
git clone https://github.com/vbc-official/emagazine-special-page-skill.git ~/.claude/skills/emagazine-special-page
```

Codex, Cursor: chép vào `.agents/skills/`. Antigravity, Gemini CLI: chép vào `~/.gemini/config/skills/`.

## Kiểm tra

```bash
python3 scripts/validate.py                                    # kiểm tra template
python3 scripts/validate.py nguon.html --dong-goi trang.html   # xuất trang và kiểm tra
python3 scripts/validate.py --mau anh.jpg                      # rút bảng màu
```

Kiểm tra trên trình duyệt cần `pip install playwright pillow` và `playwright install chromium`. Công cụ bắt được lỗi hình thức, không thay việc kiểm chứng dữ kiện và xin phép dùng ảnh.

## Giấy phép

[MIT](./LICENSE). Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
