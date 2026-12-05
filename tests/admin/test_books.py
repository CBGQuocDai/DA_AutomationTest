"""UC Quản lý sách: tạo (Bảng 17), tìm kiếm và lọc (Bảng 18), cập nhật (Bảng 19),
xuất bản (Bảng 20), xóa (Bảng 21), xem bình luận (Bảng 22)."""
import pytest

from pages.book_pages import ManageBookPage
from utils import files

pytestmark = pytest.mark.admin


@pytest.fixture
def page(admin, driver, config) -> ManageBookPage:
    admin.go("books")
    return ManageBookPage(driver, config).load()


def test_book_table_layout(page):
    """Bảng 17 bước 2: trang quản lý sách có ô tìm, 3 ô lọc, nút Thêm sách và đủ các cột."""
    for label in ["Tất cả thể loại", "Tất cả tác giả", "Tất cả trạng thái", "Thêm sách"]:
        assert page.has_text(label), f"Thiếu “{label}”"
    header = page.visible(("xpath", "//thead")).text
    for column in ["STT", "Tên sách", "Giá", "Thể loại", "Tác giả", "Đánh giá", "Trạng thái", "Thao tác"]:
        assert column in header, f"Thiếu cột {column}"
    assert len(page.titles()) <= 10, "Mỗi trang tối đa 10 sách"


def test_search_and_filter_books(page, config):
    """Bảng 18: tìm theo tên (tự lọc sau khi gõ) → lọc thêm thể loại → Đặt lại."""
    page.search(config.search_keyword)
    found = page.titles()
    assert found and all(config.search_keyword.lower() in t.lower() for t in found)

    page.choose_filter("Tất cả thể loại", config.search_category)
    assert page.has_text("Đặt lại"), "Có bộ lọc thì phải hiện nút Đặt lại"
    assert set(page.titles()) <= set(found)

    page.reset_filters()
    assert page.visible(page.SEARCH).get_attribute("value") == ""
    assert not page.has_text("Đặt lại")


def test_row_action_menu(page, config):
    """Bảng 19-22: menu thao tác của một dòng gồm Xem bình luận, (Gỡ/Đăng) xuất bản, Sửa sách, Xóa sách."""
    page.search(config.owned_book)
    items = page.open_actions(config.owned_book)
    assert items[0] == "Xem bình luận"
    assert items[1] in ("Gỡ xuất bản", "Đăng xuất bản")
    assert items[2:] == ["Sửa sách", "Xóa sách"]


def test_view_reviews(page, config):
    """Bảng 22: Xem bình luận → popup có số đánh giá, bộ lọc sao, dòng “Hiển thị x / y bình luận”."""
    page.search(config.owned_book)
    page.choose_action(config.owned_book, "Xem bình luận")
    page.wait_text("đánh giá")
    page.wait_text("Tất cả (")
    page.wait_text("bình luận")
    page.click_button("Đóng")


@pytest.mark.destructive
def test_update_book_price(page, config):
    """Bảng 19: sửa giá, không chọn file mới → bảng hiện giá mới; sau đó trả lại giá cũ."""
    title = config.owned_book
    page.search(title)
    page.choose_action(title, "Sửa sách")
    dialog = page.modal("Chỉnh sửa thông tin sách")
    price_input = page.visible(page.PRICE)
    old_price = price_input.get_attribute("value")
    assert page.visible(page.TITLE).get_attribute("value") == title
    new_price = str(int(old_price) - 1000 if int(old_price) > 1000 else int(old_price) + 1000)
    try:
        page.fill(price_input, new_price)
        page.click_button("Lưu thay đổi", within=dialog)
        page.wait_modal_closed("Chỉnh sửa thông tin sách")
        formatted = f"{int(new_price):,}".replace(",", ".")
        page.wait().until(lambda d: formatted in page.status_of(title))
    finally:
        page.load().search(title)
        page.choose_action(title, "Sửa sách")
        dialog = page.modal("Chỉnh sửa thông tin sách")
        page.fill(page.PRICE, old_price)
        page.click_button("Lưu thay đổi", within=dialog)
        page.wait_modal_closed("Chỉnh sửa thông tin sách")


@pytest.mark.destructive
@pytest.mark.slow
def test_create_and_delete_book(page):
    """Bảng 17 + Bảng 21 / Bảng 60 ca 3: tạo sách với ảnh bìa + PDF hợp lệ → dòng đầu, trạng thái
    “Đang xử lý”; sau đó xóa sách → bảng không còn dòng đó."""
    title = files.unique("Chạy đi con")
    page.create(cover=files.png_image("bia-chay-di-con.png", 256),
                pdf=files.pdf_document("chay-di-con.pdf", "Chuong 1 Chay di con"),
                title=title, description="Một câu chuyện cảm động về tình mẫu tử", price="150000")
    try:
        page.wait_modal_closed("Thêm sách mới", timeout=90)
        page.search(title)
        row = page.status_of(title)
        assert "150.000" in row
        assert any(s in row for s in ("Đang xử lý", "Chưa xuất bản", "Xử lý lỗi")), row
    finally:
        page.load().search(title)
        if page.is_visible(page.row(title), timeout=3):
            page.delete(title)
    page.search(title)
    assert not page.is_visible(page.row(title))


@pytest.mark.slow
def test_create_book_fake_pdf(page):
    """Bảng 60 ca 4: file khác đổi đuôi thành .pdf → “File tải lên phải là định dạng PDF”."""
    title = files.unique("Sách PDF giả")
    page.create(cover=files.png_image("bia-test.png"), pdf=files.text_file("khong-phai-pdf.pdf"),
                title=title, description="PDF giả", price="0")
    try:
        page.wait_text("File tải lên phải là định dạng PDF", timeout=60)
    finally:
        page.load().search(title)
        if page.is_visible(page.row(title), timeout=3):
            page.delete(title)
