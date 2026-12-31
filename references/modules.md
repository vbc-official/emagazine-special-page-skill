# Tương tác, hiệu ứng, đồ hoạ

Thư viện nằm sẵn trong `templates/special-page.html`. Gắn `data-em="ten"`, khi đóng gói `validate.py` bỏ module không dùng. Thư viện chỉ lo hành vi, **hình dáng do bạn viết cho từng trang**: cùng `moc` nhưng trang này là ga tàu, trang kia là vòng cây.

## Mười tương tác tính vào mức 3 đến 5 loại

| Nội dung có | Dùng | Bạn đọc làm gì |
| --- | --- | --- |
| Xưa và nay cùng một góc | `sosanh` | Kéo thanh giữa |
| Các mốc | `moc` | Bấm mốc, hình và chữ đổi |
| Tư liệu tối, chuyện khuất | `den` | Rọi đèn |
| Thư, bản đồ, hoa văn | `kinh` | Soi kính lúp |
| Nhiều món cùng loại | `bang` | Vuốt dãy |
| Vật có bộ phận | `giaiphau` | Bấm số trên hình |
| Quy mô | `dem` | Nhìn số chạy, cạnh hình đếm được |
| Số liệu so sánh | `bieudo` | Bấm cột xem chi tiết |
| Tác phẩm, văn bản | `giasach` | Rút gáy sách |
| Phiên bản, màu | `chon` | Đổi phiên bản |

Không có nội dung phù hợp thì không dùng. `dem` không đứng một mình làm tương tác chính.

### Cách gắn

```html
<!-- so sánh: ảnh 1 bên trái, ảnh 2 bên phải -->
<figure><div class="em-ss" data-em="sosanh"><img …><img …><input type="range" aria-label="Kéo để so sánh"><p>1959</p><p>2026</p></div>
<figcaption>… Ảnh: Thông tấn xã Việt Nam, Nhân Dân</figcaption></figure>

<!-- mốc, giải phẫu, giá sách, phiên bản: cùng một cách gắn -->
<div data-em="giaiphau">
  <svg …><g data-diem>…</g><g data-diem>…</g></svg>
  <button type="button" data-chon>1. Cổ áo</button><button type="button" data-chon>2. Tà trước</button>
  <div data-khung>…</div><div data-khung>…</div>
</div>

<!-- biểu đồ: số thật nằm trong data-gt và trong chữ, gốc trục luôn là 0 -->
<div data-em="bieudo"><button type="button" data-chon data-gt="84"><i class="em-cot"></i>Tháng 10<b>84</b></button>… <div data-khung>…</div>…</div>

<figure><div class="em-kinh" data-em="kinh" data-z="2.4"><img …><i></i></div><figcaption>…</figcaption></figure>
<figure><div class="em-den" data-em="den" style="--r:200px"><img …></div><figcaption>…</figcaption></figure>
<div class="em-bang" id="day" data-em="bang">…</div>
<div data-bang="day"><button type="button" data-d="-1" aria-label="Lùi">←</button><span data-vt></span><button type="button" data-d="1" aria-label="Tới">→</button></div>
<b data-em="dem" data-so="35482">35.482</b> <!-- năm thì thêm data-tho="1" -->
```

Khối `moc`, `giaiphau`, `giasach`, `chon`, `bieudo` nhận `--f` (thứ tự đang chọn) và `--t` (0 đến 1) để hình chạy theo: `transform:translateY(calc(var(--f)*-50px))`. Điểm và nút đang chọn có `.on` và `aria-pressed="true"`.

## Chuyển động nền, không tính vào số tương tác

| Module | Làm gì | Hợp với |
| --- | --- | --- |
| `chu` | Tít trồi lên từng từ | h1, câu trích lớn |
| `sang` | Đoạn văn sáng dần theo cuộn | Một đoạn mở bài |
| `cuon` | Đưa tiến độ cuộn vào `--p` (0 đến 1) | Cảnh ghim, tháo rời, phóng to, đổi màu |
| `chang` | Hình bám chặng đang đọc: `--p`, `--f`, nhãn | Quy trình, mốc lịch sử |
| `lop` | Nhiều lớp sâu theo chuột và cuộn | Màn đầu, cảnh nền |
| `song` | Ảnh gợn như lụa, cờ, mặt nước (WebGL) | Thời trang, biển, cờ |
| `nghieng` | Thẻ nghiêng 3D có vệt sáng | Bìa sách, đĩa nhạc, sản phẩm |
| `hat` | Hạt rơi, bay, toả; hạt có thể là chữ | Cánh hoa, giọt, con chữ |
| `ve` | Nét SVG vẽ dần | Sơ đồ, bản đồ, chữ ký |
| `phong` | Phóng ảnh toàn màn | Ảnh nhiều chi tiết |
| `han` | Đếm ngược | Sự kiện sắp tới |

Hiện khi cuộn tới, dùng lớp: `.rv` (mờ), thêm `.len` `.trai` `.phai` `.phinh`, hoặc `.rem` (kéo rèm) `.quet` (quét ngang) đặt trên `figure`/`div` bọc ảnh. `style="--i:2"` để trễ nhịp. Chất giấy: `.em-nham`.

## Cảnh ghim

```html
<section class="em-ghim" data-em="cuon" style="--cao:260vh">
  <div class="em-khung"> … hình đọc --p … </div>
</section>
```

```css
/* chạy suốt cảnh */
.nap{transform:translateY(calc(var(--p,1)*-74px))}
/* chỉ hiện từ 35% cảnh */
.chu-2{opacity:clamp(0,calc((var(--p,1) - .35)*6),1)}
/* phóng từ toàn cảnh vào chi tiết */
.anh{transform:scale(calc(1 + var(--p,0)*1.4));transform-origin:62% 40%}
```

Luôn viết giá trị dự phòng (`var(--p,1)`) là trạng thái **đầy đủ nội dung**, vì đó là thứ người tắt chuyển động nhìn thấy. Đổi bằng `data-tinh` nếu cần. Chừa 15 đến 25% cuối cảnh cho hình đứng yên để kịp đọc.

## Để mượt

- Chỉ chuyển động `transform`, `opacity`, `clip-path`. Không chuyển động `width`, `top`, `box-shadow`, `filter`.
- Mọi thứ theo cuộn đi qua `EM.cuon` và `EM.muot`, đã gộp vào một nhịp vẽ và có quán tính. Không tự thêm `scroll` listener đọc rồi ghi bố cục xen kẽ.
- Vòng lặp canvas dùng `EM.vong` để tự dừng khi ra khỏi màn hình.
- Không chiếm quyền cuộn, không thư viện cuộn mượt, không khoá trang.
- Đường cong: vào nhanh dừng êm `cubic-bezier(.16,.9,.2,1)`; vật rơi `cubic-bezier(.5,0,.9,.55)`; mở cửa, kéo rèm `cubic-bezier(.65,0,.1,1)`. Không dùng `linear` trừ quay và chạy băng.
- Thời lượng: nút 150 đến 250ms, hiện khi cuộn 700 đến 1200ms, màn mở đầu tổng dưới 2,5 giây. Tít đọc được trong giây đầu.
- `will-change` chỉ cho phần tử đang chạy liên tục.
- Đo thử: cuộn hết trang phải giữ khoảng 60 khung hình/giây.

## Để dùng được

- Tương tác nào cũng chạy bằng bàn phím và ngón tay. Dùng `button`, `input`, `dialog` thật.
- Âm thanh chỉ phát sau khi bạn đọc bấm.
- Nội dung nằm sẵn trong HTML. JavaScript chỉ thêm chuyển động.
- Giữ đoạn mã đầu trang và nút `.em-fx` trong khung: máy đặt giảm chuyển động sẽ thấy trang tĩnh và tự bật được nếu muốn.

## Tự viết module mới

Ẩn dụ thường cần một hiệu ứng riêng (mở cửa, thang máy, đóng dấu). Viết ngay trong trang, sau dấu `/*@het*/` của phần script, dùng lại `EM.cuon`, `EM.muot`, `EM.khi`, `EM.vong`:

```js
/*@het*/
var dau=document.querySelector('.con-dau');
EM.khi(dau,function(){dau.classList.add('dong')});
```

CSS nằm dưới `.fx` để bản tĩnh vẫn đủ hình.

---

# Đồ hoạ

Mục tiêu: nhìn vào thấy vật có khối, có ánh sáng, có chất liệu.

## Vẽ vật bằng SVG

1. **Chốt nguồn sáng** cho cả trang, thường từ trên bên trái. Mọi vệt sáng, mặt tối, bóng đổ theo đúng hướng đó.
2. **Chọn góc nhìn** hơi từ trên xuống: miệng ly, nắp, đĩa là hình ê-líp cùng tỷ lệ dẹt (khoảng 1:5). Thân nối hai ê-líp bằng cung `a`, không dùng hình thang đáy phẳng.
3. **Vẽ theo lớp**: khối nền, chuyển màu theo chiều cong, mặt tối phía dưới, viền sáng ở mép, vệt sáng, chi tiết nhỏ, bóng tiếp xúc, bóng đổ xa.
4. **Bóng hai tầng**: bóng tiếp xúc nhỏ, đậm, sát chân; bóng đổ dài, mờ, lệch khỏi nguồn sáng. Bóng lấy màu nền làm tối, không dùng đen thuần.
5. **Bề dày**: mép đĩa, thành ly, cạnh bìa đều có độ dày vài pixel.

### Chất liệu

| Chất liệu | Cách làm |
| --- | --- |
| Kim loại | Chuyển màu ngang 7 đến 9 điểm, xen sáng tối gắt, có dải trắng hẹp ở 20% và dải tối ở 47% |
| Thuỷ tinh | Thân trong 4 đến 14%, hai mép sáng 50%, vệt trắng dài bên trái, đáy dày sáng, miệng là ê-líp viền trắng |
| Chất lỏng | Cắt bằng `clipPath` theo lòng ly, mặt trên là ê-líp sáng hơn, đáy sẫm dần |
| Giấy | Màu ngà lệch nhẹ, lớp `.em-nham`, mép có bóng mảnh, dòng kẻ mờ |
| Vải | Ảnh vải thật với module `song`, hoặc nếp bằng chuyển màu lặp |
| Gỗ, tường | Màu nền, `feTurbulence` kéo dài một chiều, độ đậm thấp |
| Khói, hơi nước | Hai, ba nét cong trắng, `feGaussianBlur` 10 đến 14, bay lên và tan |
| Tia nắng | Dải nghiêng, làm nhoè, `mix-blend-mode: soft-light` |

`id` của gradient, filter, clipPath phải khác nhau giữa các SVG trong trang. Phần tử `filter` chuyển động liên tục rất tốn máy: làm nhoè vật đứng yên rồi chỉ đổi `opacity`, `transform` của lớp bọc.

### Cảnh nền
Ba đến năm lớp: nền trời hoặc tường, ánh sáng, vật xa mờ hơn, mặt bàn hoặc mặt đất, vật chính. Thêm `.em-nham` (đặt `--nham` từ .12 đến .3) cho mảng màu lớn đỡ bẹt.

Vật phức tạp như cảnh phố, kiến trúc, người: nếu có công cụ 3D như Blender thì dựng và kết xuất ra WebP. Không có thì chọn cách thể hiện đơn giản hơn nhưng trọn vẹn: bóng hình, nét vẽ, chữ lớn. Không vẽ mặt người thật bằng SVG.

## Xử lý ảnh

- Xem kích thước thật trước. Ảnh dưới 1200px không đặt tràn màn.
- `python3 scripts/images.py toi-uu anh-goc/ --ra ten-trang/` xuất WebP 800, 1600, 2400px, không phóng to ảnh nhỏ, xoá dữ liệu vị trí, in sẵn thẻ `img`. Giữ `width`, `height`.
- Ảnh màn đầu: `fetchpriority="high"`, không `loading="lazy"`. Ảnh dưới: `loading="lazy" decoding="async"`.
- Chỉnh `object-position` từng ảnh để không cắt mặt người, bảng tên. Xem lại ở cả hai khổ màn.
- Chữ đè ảnh cần vùng tối chuyển dần ở đúng chỗ có chữ, không phủ đen cả ảnh.
- Ảnh nhiều nguồn lệch màu: cùng xử lý nhẹ hoặc cùng chuyển đơn sắc theo màu trang.
- Chú thích đủ ai, ở đâu, khi nào, nguồn.

## Chữ làm hình
Một từ hoặc con số rất lớn, cắt mép, chồng lớp với vật, đổi độ đậm hay độ hẹp theo cuộn. Đọc được trước, lạ sau.

## Ảnh chia sẻ
`python3 scripts/images.py chia-se ten-trang.html --ra ten-trang/` chụp màn mở đầu ở 1200×630 và 1080×1920. Sắp lại cho vừa khung bằng CSS `.chup.chia-se` và `.chup.story`: tít to hơn, bỏ nút, vật chính nằm giữa vùng an toàn. Chữ phải đọc được khi thu còn 300px.

---

# Hình dạng nội dung sang bố cục

| Nội dung là | Bố cục nên thử | Module |
| --- | --- | --- |
| Chuỗi mốc có tích luỹ | Hình đứng yên ở giữa lớn dần, mốc chạy hai bên | `chang` |
| Chuỗi mốc rời | Bấm mốc, thẻ kéo ngang | `moc`, `bang` |
| Tập hợp cùng loại (12 nhà, 8 món) | Dãy phố, kệ, giá sách; mỗi món một dáng | `bang`, `phong` |
| Xưa và nay, trước và sau | Hai ảnh chung khung, kéo để so | `sosanh` |
| Vật có bộ phận | Tháo rời theo cuộn, sơ đồ đánh số | `giaiphau`, `cuon` |
| Quy trình | Vật biến đổi ghim một bên, bước chạy một bên | `chang` |
| Các bản của một thứ | Một hình, vài nút, hình đổi theo nút | `chon` |
| Số lượng | Lưới ô đếm được, tỷ lệ bằng diện tích | `dem`, `bieudo` |
| Tư liệu cần soi | Kính lúp, đèn rọi, phóng ảnh | `kinh`, `den`, `phong` |
| Không khí, chất liệu | Ảnh tràn màn, lụa gợn, nhiều lớp sâu | `song`, `lop` |
| Nhiều dòng nhập một | Nhánh SVG chảy về một điểm | `ve` |
| Câu trích | Một câu rất lớn trên mảng màu | `chu` |

## Luật xếp

- Hai cảnh liền nhau khác nhau ít nhất hai điều: nền, hướng đọc, tỷ lệ hình và chữ, có hay không tương tác.
- Tối đa hai cảnh ghim màn hình trên một trang, mỗi cảnh 200 đến 320vh.
- Thẻ chỉ dùng khi món đó thật sự là một tấm rời. Còn lại dùng kẻ dòng, lưới lệch, ảnh cắt mép.
- Mỗi màn hình có một thứ lớn nhất.
- Khoảng cách giữa cảnh 64 đến 140px. Không để cả màn hình trống khi hiệu ứng chưa chạy.
- Menu 4 đến 7 mục, trỏ tới cảnh có `id` tiếng Việt không dấu.

## Điện thoại

- Thiết kế lại ở 390px: cảnh ghim hai cột thành hình nhỏ dính trên, chữ chạy dưới.
- Vùng bấm từ 44px. Không cần rê chuột mới dùng được.
- Băng ngang hở mép món kế tiếp để biết còn nữa.
- Tít `clamp()` không rớt chữ lẻ, không tràn. Ảnh có bản nhỏ qua `srcset`.
