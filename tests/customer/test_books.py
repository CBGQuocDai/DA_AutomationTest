"""UC Tìm kiếm và xem sách (Bảng 12), Nghe sách nói (Bảng 13), Mua sách (Bảng 14),
Yêu thích (Bảng 15), Đánh giá và nhận xét (Bảng 16)."""
import pytest

from pages.customer_pages import BookDetailPage, BooksPage, ProfilePage

pytestmark = pytest.mark.customer


class TestSearchAndViewBook:
    def test_search_by_keyword_and_category(self, driver, config):
        """Bảng 12 bước 3-4: nhập từ khóa + chọn thể loại → chỉ còn sách thỏa cả hai."""
        page = BooksPage(driver, config).load()
        page.search(config.search_keyword)
        titles = page.titles()
        assert titles, f"Không có sách nào khớp “{config.search_keyword}”"
        assert all(config.search_keyword.lower() in t.lower() for t in titles), titles

        page.choose_category(config.search_category)
        filtered = page.titles()
        assert filtered and set(filtered) <= set(titles), "Lọc thêm thể loại phải thu hẹp kết quả"
        assert "category=" in page.path and "search=" in page.path

    def test_view_book_detail(self, driver, config):
        """Bảng 12 bước 5-6: chọn một sách → trang chi tiết có tên, giá/nút nghe, mô tả."""
        detail = BooksPage(driver, config).open_book_by_search(config.unowned_book)
        assert detail.has_text(config.unowned_book)
        assert detail.is_visible(detail.LISTEN), "Trang chi tiết phải có nút nghe"

    def test_search_no_result(self, driver, config):
        """Bảng 12 – ngoại lệ 4.1: không có sách nào khớp → danh sách rỗng."""
        page = BooksPage(driver, config).load()
        page.search("zzzkhongcosachnaozzz")
        page.wait_text("Không tìm thấy sách phù hợp")
        assert page.titles() == []


class TestListen:
    def test_listen_preview_without_purchase(self, customer, driver, config):
        """Bảng 13 – ngoại lệ 2.1: chưa mua sách → vẫn nghe thử được chương đầu."""
        detail = BooksPage(driver, config).open_book_by_search(config.unowned_book)
        assert not detail.is_owned(), f"Tài khoản test đã mua “{config.unowned_book}”, đổi UNOWNED_BOOK_TITLE"
        assert detail.visible(detail.LISTEN).text.strip() == "Nghe thử miễn phí"
        detail.listen()

    def test_listen_owned_book(self, customer, driver, config):
        """Bảng 13 – luồng chính: sách đã mua → bấm Nghe, trình phát hiện ra."""
        detail = BooksPage(driver, config).open_book_by_search(config.owned_book)
        assert detail.is_owned(), f"Tài khoản test chưa mua “{config.owned_book}”, đổi OWNED_BOOK_TITLE"
        detail.listen()


class TestBuyBook:
    def test_buy_shows_vietqr(self, customer, driver, config):
        """Bảng 14 bước 1-2: bấm Mua sách → hiện mã QR VietQR để chuyển khoản.

        Bước 3-5 (chuyển khoản thật, SePay gọi webhook) không tự động hóa được trên giao diện."""
        detail = BooksPage(driver, config).open_book_by_search(config.unowned_book)
        qr = detail.buy()
        assert qr.get_attribute("src"), "Ảnh QR chưa có nội dung"
        assert detail.has_text("Thanh toán VietQR")

    def test_owned_book_cannot_buy_again(self, customer, driver, config):
        """Bảng 14 – ngoại lệ 1.1 / Bảng 60 ca 9: sách đã sở hữu → không còn nút Mua, hiện “Đã sở hữu sách”."""
        detail = BooksPage(driver, config).open_book_by_search(config.owned_book)
        assert detail.is_owned()
        assert not detail.is_visible(detail.BUY)


class TestFavorite:
    @pytest.mark.destructive
    def test_toggle_favorite(self, customer, driver, config):
        """Bảng 15: bấm yêu thích → sách có trong mục Yêu thích; bấm lại → bỏ khỏi danh sách (ngoại lệ 2.1)."""
        title = config.unowned_book
        detail = BooksPage(driver, config).open_book_by_search(title)
        url = driver.current_url
        if detail.is_favorite():          # đưa về trạng thái chưa yêu thích trước khi kiểm tra
            detail.toggle_favorite()
        try:
            assert detail.toggle_favorite() is True
            profile = ProfilePage(driver, config).load().open_tab("Yêu thích")
            assert title in profile.favorite_titles()
        finally:
            driver.get(url)
            detail = BookDetailPage(driver, config).wait_loaded()
            if detail.is_favorite():
                detail.toggle_favorite()
        profile = ProfilePage(driver, config).load().open_tab("Yêu thích")
        assert title not in profile.favorite_titles()

    def test_favorite_requires_login(self, driver, config):
        """Bảng 15 – ngoại lệ 1.1: chưa đăng nhập → chuyển sang đăng nhập."""
        detail = BooksPage(driver, config).open_book_by_search(config.unowned_book)
        detail.click(detail.FAVORITE_ADD)
        detail.wait_url_contains("/customer/login")
        assert "redirect=" in detail.path


class TestReview:
    def test_review_requires_purchase(self, customer, driver, config):
        """Bảng 16 – ngoại lệ 4.1 / Bảng 60 ca 10: sách chưa mua → không gửi được đánh giá."""
        detail = BooksPage(driver, config).open_book_by_search(config.unowned_book)
        detail.wait_text("Bạn cần sở hữu sách để chia sẻ đánh giá.")
        assert not detail.is_visible(detail.REVIEW_TEXT)

    def test_review_section_of_owned_book(self, customer, driver, config):
        """Bảng 16 bước 1-2: phần Đánh giá hiển thị điểm và danh sách đánh giá của sách đã mua."""
        detail = BooksPage(driver, config).open_book_by_search(config.owned_book)
        detail.wait_text("Chỉ người đã mua sách mới có thể gửi đánh giá")
