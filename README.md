# DA – Kiểm thử tự động giao diện bằng Selenium

Bộ kiểm thử đầu cuối (end-to-end) cho website sách nói của đồ án: website khách hàng và trang quản trị.

Các test viết theo kịch bản use case trong tài liệu **Đồ án tốt nghiệp**: Bảng 7–43 (kịch bản chính và ngoại lệ) và Bảng 60 (các trường hợp kiểm thử chức năng chính). Bảng đối chiếu từng use case với test nằm ở [`docs/test-cases.md`](docs/test-cases.md).

- **Công nghệ:** Python 3.11+, Selenium 4, pytest, pytest-html
- **Mô hình:** Page Object Model. Mỗi màn hình là một lớp trong `pages/`; test trong `tests/` chỉ gọi các lớp này.
- **Trình duyệt:** Chrome (mặc định) hoặc Firefox. Selenium Manager tự tải driver, không cần cài chromedriver.

## Cấu trúc

```
conftest.py            fixture dùng chung: trình duyệt, đăng nhập sẵn, chụp màn hình khi lỗi
pages/                 Page Object cho từng màn hình
  base_page.py         chờ, click, nhập liệu, tìm theo chữ hiển thị, popup, toast
  auth_pages.py        đăng nhập/đăng ký khách hàng, đăng nhập/đổi mật khẩu/đăng xuất quản trị
  customer_pages.py    danh sách sách, chi tiết sách, yêu thích, tài khoản
  catalog_pages.py     quản lý tác giả, quản lý thể loại
  voice_page.py        quản lý giọng đọc
  book_pages.py        quản lý sách, chi tiết sách (chương, audio)
  statistics_page.py   thống kê
tests/customer/        UC của khách hàng (Bảng 7, 11–16)
tests/admin/           UC của quản trị viên (Bảng 8–10, 17–43)
utils/config.py        đọc cấu hình từ .env
utils/files.py         tự sinh file mẫu để tải lên (ảnh PNG, audio WAV, PDF, file sai định dạng/quá lớn)
docs/test-cases.md     bảng đối chiếu use case ↔ test
```

## Cài đặt

Cần có Python 3.11 trở lên và Google Chrome.

```bash
git clone <repo-url> && cd DA_AutomationTest
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # rồi sửa .env cho đúng môi trường
```

## Cấu hình (`.env`)

| Biến | Ý nghĩa |
|---|---|
| `BASE_URL` | Địa chỉ frontend, ví dụ `http://localhost:3000` |
| `BROWSER`, `HEADLESS`, `TIMEOUT` | `chrome` hoặc `firefox`; `HEADLESS=true` để chạy không mở cửa sổ; `TIMEOUT` là số giây chờ tối đa mỗi bước |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Tài khoản quản trị |
| `CUSTOMER_EMAIL`, `CUSTOMER_PASSWORD` | Tài khoản khách hàng có sẵn |
| `OWNED_BOOK_TITLE` | Sách đã xuất bản mà khách hàng trên **đã mua** |
| `UNOWNED_BOOK_TITLE` | Sách đã xuất bản mà khách hàng trên **chưa mua** |
| `SEARCH_KEYWORD`, `SEARCH_CATEGORY` | Từ khóa và thể loại để thử tìm kiếm, lọc |
| `ADMIN_BOOK_TITLE` | Sách dùng để thử thêm/sửa/xóa chương. Test tự tạo chương mới rồi xóa đi, không đụng vào chương có sẵn |
| `ASSIGNED_AUTHOR`, `ASSIGNED_CATEGORY`, `ASSIGNED_VOICE` | Tác giả, thể loại, giọng đọc **đang được gán cho sách**, dùng để thử ngoại lệ “không xóa được” |

Dữ liệu mẫu phải khớp với database đang chạy. Nếu sai, các test liên quan sẽ báo lỗi kèm lời nhắc cần đổi biến nào.

## Chạy test

Backend và frontend phải đang chạy và truy cập được tại `BASE_URL`.

```bash
pytest                                   # chạy tất cả
pytest tests/customer                    # chỉ phía khách hàng
pytest tests/admin/test_authors.py       # một file
pytest -k "login"                        # theo tên
pytest -m "not slow and not tts"         # bỏ các test chạy lâu / cần TTS worker
pytest -m "not destructive"              # chỉ các test không tạo/sửa dữ liệu
```

Sau khi chạy:
- Báo cáo HTML nằm ở `reports/report.html`.
- Test nào lỗi thì có ảnh chụp màn hình `reports/<tên-test>.png`.

### Nhóm test (marker)

| Marker | Ý nghĩa |
|---|---|
| `customer` / `admin` | Chức năng của khách hàng / quản trị viên |
| `destructive` | Có tạo, sửa hoặc xóa dữ liệu. Test **tự dọn lại** sau khi chạy (xóa dữ liệu vừa tạo, trả lại giá trị cũ). Riêng `test_register_success` mỗi lần chạy tạo một tài khoản `autotest.xxxx@example.com`, vì hệ thống chưa có chức năng xóa tài khoản |
| `slow` | Có tải file lên hoặc chờ xử lý nền |
| `tts` | Cần TTS worker đang chạy để tạo audio bằng AI (bật VM `tts-worker`) |

Dữ liệu do test tạo ra đều có hậu tố `AT-xxxxxx`, ví dụ `Trinh thám AT-1a2b3c`. Nếu một lần chạy bị ngắt giữa chừng, tìm theo `AT-` trên trang quản trị để dọn.

## Những phần không tự động hóa được

- **Bảng 14, bước 3–5 (chuyển khoản thật, SePay gọi webhook xác nhận):** test chỉ kiểm tra tới bước hiện mã QR VietQR.
- **Bảng 13, bước 4–5 (lưu tiến độ nghe định kỳ):** chỉ kiểm tra trình phát mở được. Tiến độ lưu ở backend nên kiểm thử tốt hơn ở tầng API.
- **Bảng 16, luồng gửi đánh giá thành công:** mỗi tài khoản chỉ đánh giá được một lần cho mỗi sách và không xóa được đánh giá, nên chạy lại sẽ luôn rơi vào ngoại lệ 4.2. Test chỉ kiểm tra ngoại lệ “chưa mua sách”.
