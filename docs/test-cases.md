# Đối chiếu use case ↔ test tự động

Số bảng theo tài liệu *Đồ án tốt nghiệp*. Mục 2.1.3 gồm kịch bản chính các chức năng (Bảng 7–43); Bảng 60 là các trường hợp kiểm thử chức năng chính.

## Khách hàng

| Bảng | Use case | Kịch bản | Test |
|---|---|---|---|
| 7 | Đăng nhập | Luồng chính | `tests/customer/test_auth.py::TestCustomerLogin::test_login_success` |
| 7 | Đăng nhập | 4.1 Sai email/mật khẩu (Bảng 60 ca 2) | `::test_login_wrong_password` |
| 7 | Đăng nhập | Bỏ trống email, mật khẩu | `::test_login_empty_fields` |
| 11 | Đăng ký | Luồng chính | `::TestCustomerRegister::test_register_success` |
| 11 | Đăng ký | Bước 1: từ màn hình đăng nhập chọn Đăng ký | `::test_register_from_login_link` |
| 11 | Đăng ký | 4.1 Bỏ trống họ tên | `::test_register_empty_full_name` |
| 11 | Đăng ký | 4.2 Email sai định dạng | `::test_register_invalid_email` |
| 11 | Đăng ký | 4.3 Mật khẩu ngắn | `::test_register_short_password` |
| 11 | Đăng ký | 4.4 Email đã tồn tại (Bảng 60 ca 1) | `::test_register_existing_email` |
| 12 | Tìm kiếm và xem sách | Bước 3–4: từ khóa + thể loại | `tests/customer/test_books.py::TestSearchAndViewBook::test_search_by_keyword_and_category` |
| 12 | Tìm kiếm và xem sách | Bước 5–6: xem chi tiết | `::test_view_book_detail` |
| 12 | Tìm kiếm và xem sách | 4.1 Không có kết quả | `::test_search_no_result` |
| 13 | Nghe sách nói | Luồng chính (sách đã mua) | `::TestListen::test_listen_owned_book` |
| 13 | Nghe sách nói | 2.1 Chưa mua: nghe thử chương đầu | `::test_listen_preview_without_purchase` |
| 14 | Mua sách | Bước 1–2: hiện mã QR VietQR | `::TestBuyBook::test_buy_shows_vietqr` |
| 14 | Mua sách | 1.1 Đã sở hữu (Bảng 60 ca 9) | `::test_owned_book_cannot_buy_again` |
| 15 | Yêu thích | Luồng chính + 2.1 bỏ yêu thích | `::TestFavorite::test_toggle_favorite` |
| 15 | Yêu thích | 1.1 Chưa đăng nhập | `::test_favorite_requires_login` |
| 16 | Đánh giá | Bước 1–2: phần đánh giá | `::TestReview::test_review_section_of_owned_book` |
| 16 | Đánh giá | 4.1 Chưa mua sách (Bảng 60 ca 10) | `::test_review_requires_purchase` |

## Quản trị viên

| Bảng | Use case | Kịch bản | Test |
|---|---|---|---|
| 8 | Đăng nhập quản trị | Luồng chính | `tests/admin/test_auth.py::TestAdminLogin::test_login_success` |
| 8 | Đăng nhập quản trị | 4.1 Bỏ trống | `::test_login_empty_fields` |
| 8 | Đăng nhập quản trị | 4.2 Sai mật khẩu / sai định dạng email | `::test_login_wrong_password`, `::test_login_invalid_email_format` |
| 9 | Đổi mật khẩu | Luồng chính (đổi rồi đổi lại) | `::TestChangePassword::test_change_password_success` |
| 9 | Đổi mật khẩu | 4.1 Mật khẩu hiện tại sai | `::test_wrong_current_password` |
| 9 | Đổi mật khẩu | 4.2 Nhập lại không khớp | `::test_confirm_mismatch` |
| 9 | Đổi mật khẩu | 4.3 Sai quy tắc (độ dài, loại ký tự) | `::test_new_password_rule[...]` |
| 10 | Đăng xuất | Luồng chính | `::TestLogout::test_logout` |
| 17 | Tạo sách mới | Bước 2: giao diện trang quản lý sách | `tests/admin/test_books.py::test_book_table_layout` |
| 17 + 21 | Tạo sách + xóa sách | Luồng chính (Bảng 60 ca 3) | `::test_create_and_delete_book` |
| 17 | Tạo sách mới | PDF giả (Bảng 60 ca 4) | `::test_create_book_fake_pdf` |
| 18 | Tìm kiếm và lọc sách | Luồng chính | `::test_search_and_filter_books` |
| 19 | Cập nhật thông tin sách | Luồng chính (sửa giá rồi trả lại) | `::test_update_book_price` |
| 19–22 | Menu thao tác của sách | Các mục trong menu | `::test_row_action_menu` |
| 20 | Xuất bản / gỡ xuất bản | Chương thiếu audio (Bảng 60 ca 7), xuất bản lại | `tests/admin/test_chapters.py::test_publish_requires_audio_for_every_chapter` |
| 22 | Xem chi tiết bình luận | Luồng chính | `tests/admin/test_books.py::test_view_reviews` |
| 23 | Thêm chương | Luồng chính | `tests/admin/test_chapters.py::test_add_chapter` |
| 24 | Sửa tiêu đề và thứ tự chương | Luồng chính | `::test_rename_chapter` |
| 25 | Hiệu đính nội dung chương | Luồng chính (Chưa lưu → Ctrl+S → Đã lưu) | `::test_edit_chapter_content` |
| 26 | Tạo audio bằng AI | Chương chưa có nội dung (Bảng 60 ca 5) | `::test_audio_for_empty_chapter` |
| 26 | Tạo audio bằng AI | Luồng chính (Bảng 60 ca 6), cần TTS worker | `::test_generate_audio_with_ai` |
| 27 | Tải lên audio có sẵn | Luồng chính | `::test_upload_audio` |
| 28 | Xóa chương | Luồng chính | `::test_delete_chapter` |
| 29 | Thêm tác giả | Luồng chính | `tests/admin/test_authors.py::test_add_author` |
| 29 | Thêm tác giả | 5.1 Hủy | `::test_add_author_cancel` |
| 29 | Thêm tác giả | 6.1 Sai định dạng ảnh | `::test_add_author_wrong_image_type` |
| 29 | Thêm tác giả | 6.2 Ảnh lớn hơn 5 MB | `::test_add_author_image_too_large` |
| 29 | Thêm tác giả | 6.3 Bỏ trống | `::test_add_author_empty_fields` |
| 30 | Cập nhật tác giả | Luồng chính | `::test_update_author` |
| 30 | Cập nhật tác giả | 4.3 Xóa trắng tên | `::test_update_author_empty_name` |
| 31 | Xóa tác giả | Luồng chính | `::test_delete_author` |
| 31 | Xóa tác giả | 3.1 Hủy | `::test_delete_author_cancel` |
| 31 | Xóa tác giả | 4.1 Đang gán cho sách (Bảng 60 ca 11) | `::test_delete_author_assigned_to_book` |
| 32 | Tìm kiếm tác giả | Luồng chính | `::test_search_author` |
| 32 | Tìm kiếm tác giả | 2.1 Không khớp + Xóa bộ lọc | `::test_search_author_no_result` |
| 33 | Thêm thể loại | Luồng chính | `tests/admin/test_categories.py::test_add_category` |
| 33 | Thêm thể loại | 5.1 Hủy | `::test_add_category_cancel` |
| 33 | Thêm thể loại | 6.1 Bỏ trống tên | `::test_add_category_empty_name` |
| 33 | Thêm thể loại | 6.2 Tên đã tồn tại | `::test_add_category_duplicate_name` |
| 34 | Cập nhật thể loại | Luồng chính | `::test_update_category` |
| 34 | Cập nhật thể loại | 4.2 Trùng tên thể loại khác | `::test_update_category_duplicate_name` |
| 35 | Xóa thể loại | Luồng chính | `::test_delete_category` |
| 35 | Xóa thể loại | 4.1 Đang gán cho sách | `::test_delete_category_assigned_to_book` |
| 36 | Tìm kiếm thể loại | Luồng chính | `::test_search_category` |
| 36 | Tìm kiếm thể loại | 2.1 Không khớp + Xóa bộ lọc | `::test_search_category_no_result` |
| 37 | Thêm giọng đọc | Luồng chính | `tests/admin/test_voices.py::test_add_voice` |
| 37 | Thêm giọng đọc | 5.1 Hủy | `::test_add_voice_cancel` |
| 37 | Thêm giọng đọc | 6.1 Bỏ trống tên | `::test_add_voice_empty_name` |
| 37 | Thêm giọng đọc | 6.2 Chưa chọn file | `::test_add_voice_missing_audio` |
| 37 | Thêm giọng đọc | 6.3 Sai định dạng | `::test_add_voice_wrong_format` |
| 37 | Thêm giọng đọc | 6.4 File lớn hơn 10 MB | `::test_add_voice_file_too_large` |
| 38 | Nghe thử giọng đọc | Luồng chính | `::test_play_voice_sample` |
| 39 | Cập nhật giọng đọc | Luồng chính | `::test_update_voice` |
| 40 | Xóa giọng đọc | Luồng chính | `::test_delete_voice` |
| 40 | Xóa giọng đọc | 6.1 Đang gán cho sách | `::test_delete_voice_assigned_to_book` |
| 41 | Tìm kiếm giọng đọc | Luồng chính | `::test_search_voice` |
| 41 | Tìm kiếm giọng đọc | 2.1 Không khớp + Xóa bộ lọc | `::test_search_voice_no_result` |
| 42 | Thống kê tổng quan và doanh thu | Tab mặc định, các khối số liệu | `tests/admin/test_statistics.py::test_overview_is_default_tab` |
| 42 | Thống kê tổng quan và doanh thu | Chuyển 6/12 tháng | `::test_switch_revenue_range` |
| 42 | Thống kê tổng quan và doanh thu | Làm mới | `::test_refresh` |
| 43 | Bán chạy theo kỳ | Kỳ mặc định 30 ngày, chuyển sang “Từ trước đến nay” | `::test_bestsellers_by_period` |

## Bảng 60 – các ca kiểm thử chức năng chính

| Ca | Trường hợp | Test |
|---|---|---|
| 1 | Đăng ký bằng email đã tồn tại | `test_register_existing_email` |
| 2 | Đăng nhập sai mật khẩu | `test_login_wrong_password` (khách hàng và quản trị) |
| 3 | Tạo sách với PDF hợp lệ | `test_create_and_delete_book` |
| 4 | Tạo sách với file khác đổi đuôi .pdf | `test_create_book_fake_pdf` |
| 5 | Tạo audio cho chương chưa có nội dung | `test_audio_for_empty_chapter` |
| 6 | Tạo audio cho chương có nội dung | `test_generate_audio_with_ai` (marker `tts`) |
| 7 | Xuất bản sách còn chương chưa có audio | `test_publish_requires_audio_for_every_chapter` |
| 8 | Mua sách: chuyển khoản đúng số tiền | Không tự động hóa được trên giao diện (cần chuyển khoản thật và webhook SePay). Có test tới bước hiện QR: `test_buy_shows_vietqr` |
| 9 | Mua sách đã sở hữu | `test_owned_book_cannot_buy_again` |
| 10 | Đánh giá sách chưa mua | `test_review_requires_purchase` |
| 11 | Xóa tác giả đang gán cho sách | `test_delete_author_assigned_to_book` |
