---
name: emagazine_special_page
description: >-
  Thiết kế trang đặc biệt e-magazine động cho báo, tạp chí, trang tin, mọi chủ đề. Chỉ cần vài dòng yêu cầu, nội dung thô, bộ ảnh hoặc link một trang báo, skill tự tìm ẩn dụ thị giác, chọn màu, phông, chia chương, vẽ đồ hoạ, gắn tương tác và xuất một file HTML. Dùng khi người dùng nói "e-magazine", "trang đặc biệt", "special page", "longform", "trang tương tác", "nhìn lại năm", hoặc muốn biến bài viết, hồ sơ nhân vật, thương hiệu, lịch sử đơn vị thành trang có hiệu ứng. | Bespoke animated e-magazine special pages from minimal input.
---

# Trang đặc biệt e-magazine

Mỗi trang là một thiết kế riêng cho một câu chuyện. Phép thử: thay tên nhân vật hay đơn vị bằng tên khác mà trang vẫn hợp thì phải làm lại.

Trả lời bằng ngôn ngữ của người dùng. Không đòi brief, không bắt chọn bố cục hay hiệu ứng.

## Nhận gì cũng làm được

| Người dùng đưa | Cách làm |
| --- | --- |
| Vài dòng yêu cầu | Tra nguồn chính thống, lập bảng dữ kiện, rồi làm |
| Nội dung thô | Giữ đúng dữ kiện và tên riêng, biên tập lại cho gọn, xếp thành chương |
| Bộ ảnh | Xem từng ảnh, đọc tên file, chú thích, dữ liệu kèm ảnh. Không đoán danh tính người trong ảnh. Hỏi gộp một lần những credit còn thiếu |
| Link một trang báo | Lấy dữ kiện, viết lại hoàn toàn bằng lời mới, đối chiếu thêm nguồn khác, ghi tên báo ở Nguồn tham khảo |

Chỉ dừng để hỏi khi: không xác định được chủ ảnh, hai nguồn trái nhau về điều quan trọng, hoặc thông tin có thể gây hại cho người thật. Gộp thành một lần hỏi, phần không vướng thì làm tiếp. Tên trang, logo, đường dẫn chưa có thì để giá trị trung tính và báo lại khi giao.

## Luật cứng

**Thiết kế**
- Mỗi chủ đề một ẩn dụ thị giác suy ra từ nội dung.
- Hệ màu rút từ ảnh thật hoặc chất liệu thật. Phông hợp tính cách nhân vật, thương hiệu, thời kỳ. Nhịp chương riêng.
- Cấm dùng một khuôn cho mọi trang. Cấm bê nguyên bố cục, màu, phông, module của trang tham khảo.
- 5 đến 8 chương. 3 đến 5 loại tương tác, loại nào cũng phải trả lời được "vì sao nội dung này cần nó".

**Nguồn tin và ảnh**
- Chỉ dùng: báo chí chính thống, hãng thông tấn, cơ quan nhà nước, ban tổ chức, trang chính thức của nhân vật hoặc đơn vị, tư liệu người dùng cung cấp.
- Cấm: Wikipedia và mọi loại wiki, Wikimedia Commons, nguồn mở hay cộng đồng chỉnh sửa, blog cá nhân, diễn đàn, Pinterest, ảnh không rõ chủ. Không dùng cả để tra nhanh.
- Dưới từng ảnh có `Ảnh: <chủ ảnh>`. Ảnh lấy từ báo mà báo ghi nguồn khác thì ghi đúng nguồn gốc. Không xác định được chủ ảnh thì bỏ ảnh.
- Ghi credit không đồng nghĩa có quyền đăng. Khi giao trang, liệt kê ảnh của bên thứ ba để người dùng xin phép.
- Cuối trang có mục **Nguồn tham khảo** liệt kê tên các cơ quan đã dùng, chỉ ghi tên, không gắn link.
- Không bịa số liệu, ngày, trích dẫn, giải thưởng. Không tạo ảnh giả người thật, sự kiện thật. Hình tự vẽ ghi `Hình dựng: <tên trang>`.
- Dữ kiện quan trọng cần hai nguồn độc lập, hoặc một văn bản chính thức. Số biến động kèm ngày xem.

**Chữ**
- Tiêu đề viết hoa chữ đầu và tên riêng: "Dãy phố đột nhập". Cấm "Dãy Phố Đột Nhập".
- Tít chương nói về nội dung, không phải nhãn chung như "Hành trình phát triển".
- Bản tiếng Anh: tên riêng tiếng Việt viết không dấu (Dao Duy Anh, Ha Noi), tiêu đề kiểu câu thường.
- Thân bài không có link sang bài khác. Không có "Đọc thêm", "Xem thêm", "Bài liên quan". Link liên hệ chính thức của nhân vật hoặc đơn vị thì thêm thuộc tính `data-chinh-thuc`.

## Quy trình

1. **Lập sổ dữ kiện** từ `templates/fact-ledger.csv`, xem mục Sổ dữ kiện. Ghi thêm cho từng ảnh: nội dung, kích thước, hướng sáng. Tối ưu ảnh: `python3 scripts/images.py toi-uu anh-goc/ --ra ten-trang/`. Ảnh công cụ báo nhỏ thì không đặt tràn màn.
2. **Chọn kiểu trang** trong `references/page-types.md`: chân dung, thương hiệu, lịch sử tổ chức, nhìn lại năm. Chủ đề khác thì lấy kiểu gần nhất hoặc ghép hai kiểu.
3. **Tìm ẩn dụ.** Nghĩ ba ý, loại ý dùng được cho chủ đề khác, chọn một, viết ra:
   > Trang này là **[vật hoặc hành động]** vì **[chi tiết có thật trong nội dung]**. Bạn đọc **[làm gì]** để **[thấy gì]**.
4. **Rút màu** từ ảnh thật: `python3 scripts/validate.py --mau anh1.jpg anh2.jpg`. Không có ảnh thì lấy màu từ chất liệu của ẩn dụ. Chọn phông theo bảng trong `page-types.md`.
5. **Chia chương.** Mỗi chương ghi: một ý, một hình lớn, kiểu bố cục, tương tác hoặc đứng yên. Hai chương liền nhau phải khác nền và khác bố cục.
6. **Dựng.** Chép `templates/special-page.html` thành `ten-trang.nguon.html`. Khung chỉ có phần đầu, thư viện hiệu ứng, mục nguồn, chân trang. Toàn bộ chương và CSS viết mới. Cách gắn tương tác, vẽ đồ hoạ, giữ độ mượt nằm trong `references/modules.md`.
7. **Kiểm tra và xuất:**
   ```bash
   python3 scripts/validate.py ten-trang.nguon.html --dong-goi ten-trang.html --so so-du-kien.csv
   ```
   Sửa hết lỗi. Đặt file nguồn và file ra cùng thư mục với ảnh.
8. **Tự nhìn lại.** Mở `kiem-tra/tong-1440.jpg`, `tong-390.jpg`, `tinh.png`, `khong-js.png` và so với bảng dưới. Bấm thử từng tương tác bằng chuột, chạm và bàn phím. Lặp lại tới khi đạt.
9. **Làm ảnh chia sẻ:** `python3 scripts/images.py chia-se ten-trang.html --ra ten-trang/` cho ra `chia-se.jpg` (Facebook, Zalo) và `story.jpg` (Story, Reels). Mở xem cả hai, khai `chia-se.jpg` vào `og:image`.
10. **Làm bản tiếng Anh**, xem mục Bản tiếng Anh. Bỏ bước này khi người dùng chỉ cần tiếng Việt.
11. **Giao trang để duyệt.** Gửi trang, ảnh chia sẻ và sổ dữ kiện. Nói ngắn: ẩn dụ đã chọn, dữ kiện cần xác nhận, ảnh cần xin phép, giá trị đang để tạm.
12. **Đăng** khi người dùng đã duyệt, xem mục Đăng lên VPS.

## Sổ dữ kiện

Mỗi số liệu, ngày tháng, câu trích và ảnh trên trang có một dòng trong `so-du-kien.csv`:

| Cột | Ghi gì |
| --- | --- |
| `loai` | `so`, `ngay`, `trich`, `su_kien`, `anh` |
| `noi_dung` | Dữ kiện đúng như nguồn viết. Câu trích ghi nguyên văn. Ảnh ghi tên file |
| `co_quan` | Tên cơ quan báo chí hoặc đơn vị. Với ảnh là chủ ảnh |
| `url` | Địa chỉ bài gốc, chỉ dùng nội bộ, không đưa lên trang |
| `ngay_dang`, `ngay_xem` | Ngày bài đăng, ngày tra cứu |
| `doi_chieu` | Nguồn thứ hai |
| `trang_thai` | `cho_duyet`, `da_duyet`, `bo` |

Mọi dòng bắt đầu ở `cho_duyet`. Chỉ đổi thành `da_duyet` khi người dùng xác nhận. Kiểm tra với `--so` sẽ chặn câu trích và chủ ảnh chưa có trong sổ, và báo các con số chưa có nguồn. Sổ không đăng lên website.

## Bản tiếng Anh

- Chép `ten-trang.nguon.html` thành `ten-trang-en.nguon.html`, giữ nguyên `id`, bố cục, tương tác, ảnh, số liệu. Chỉ dịch chữ, `alt`, credit (`Photo:`), nhãn nút.
- Viết lại cho người đọc quốc tế, giải thích ngắn những điều người Việt đã biết. Câu trích ghi là bản dịch.
- `<html lang="en">`, tên riêng tiếng Việt không dấu, tiêu đề kiểu câu thường, số theo kiểu 35,482.
- Cả hai bản điền `{{HREFLANG}}` bằng hai thẻ `<link rel="alternate" hreflang="vi|en" href="...">` và `{{NUT_NGON_NGU}}` bằng `<a class="nn" hreflang="en" lang="en" href="/ten-trang-en.html">English</a>` hoặc `<a class="nn" hreflang="vi" lang="vi" href="/ten-trang.html">Tiếng Việt</a>`. Trang chỉ có một ngôn ngữ thì để trống.
- Website đã có quy tắc đường dẫn tiếng Anh thì theo quy tắc đó.
- So hai bản: `python3 scripts/validate.py ten-trang.html --ban-en ten-trang-en.html`.

## Đăng lên VPS

Chỉ đăng khi người dùng đã xem trang và nói đăng. Lời yêu cầu làm trang chưa phải là lời duyệt.

```bash
# xem trước: file nào mới, file nào bị ghi đè
python3 scripts/deploy.py ten-trang.html ten-trang-en.html --anh ten-trang/ --may TEN_SSH --thu-muc /www/wwwroot/tenmien.vn --url https://tenmien.vn
# người dùng đồng ý thì chạy lại, thêm --dang
```

- Công cụ ghi đè thẳng và **không sao lưu bản cũ**. Có file bị ghi đè thì nói rõ tên file cho người dùng trước khi thêm `--dang`.
- Dùng SSH key có sẵn. Không hỏi, không nhận mật khẩu trong chat.
- Máy đang chạy skill không nối được SSH thì dùng công cụ SSH hoặc terminal aaPanel có trong phiên, làm đúng các bước trên.
- Đăng xong mở đường dẫn thật ở khổ máy tính và điện thoại, rồi mới báo là đã đăng.

## Đạt hay chưa

| Đạt | Chưa đạt |
| --- | --- |
| Màn đầu nhìn là biết chủ đề, có một chuyển động đáng nhớ | Nền chuyển màu, tít to, nút bấm |
| Hình có khối, chất liệu, nguồn sáng thống nhất | Hình phẳng, biểu tượng, emoji |
| Mỗi chương một bố cục | Hàng thẻ bo góc lặp lại, mọi thứ cùng mờ rồi trồi lên |
| Cuộn mượt 60 khung hình/giây, tương tác bấm là hiểu | Giật, chiếm quyền cuộn, phải đọc hướng dẫn |
| Điện thoại có bố cục riêng | Bản máy tính bị bóp nhỏ |
| Tắt chuyển động, tắt JavaScript vẫn đọc đủ | Mất chữ, khoảng trống lớn |

Chủ đề mất mát, tang lễ, thiên tai: chuyển động chậm và ít, không hạt bay, không trò chơi.
