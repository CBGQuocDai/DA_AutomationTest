"""UC Quản lý tác giả: thêm (Bảng 29), cập nhật (Bảng 30), xóa (Bảng 31), tìm kiếm (Bảng 32)."""
import pytest

from pages.catalog_pages import AuthorPage
from utils import files

pytestmark = pytest.mark.admin


@pytest.fixture
def page(admin, driver, config) -> AuthorPage:
    admin.go("authors")
    return AuthorPage(driver, config).load()


@pytest.fixture
def new_author(page):
    """Tạo một tác giả mẫu cho test; xóa đi sau khi test xong (nếu test chưa tự xóa)."""
    name = files.unique("Nguyễn Ngọc Tư")
    page.add(files.png_image("nguyen-ngoc-tu.png"), name, "Nhà văn Nam Bộ, tác giả Cánh đồng bất tận")
    page.wait_toast(f"Đã thêm tác giả “{name}”")
    yield name
    page.load().search(name)
    if page.has_row(name):
        page.delete(name)


@pytest.mark.destructive
def test_add_author(page):
    """Bảng 29 – luồng chính: thêm tác giả → thông báo, số lượng tăng 1."""
    before = page.total()
    name = files.unique("Nguyễn Ngọc Tư")
    try:
        page.add(files.png_image("nguyen-ngoc-tu.png"), name, "Nhà văn Nam Bộ, tác giả Cánh đồng bất tận")
        page.wait_toast(f"Đã thêm tác giả “{name}”")
        page.wait_modal_closed(page.ADD_TITLE)
        page.wait().until(lambda d: page.total() == before + 1)
    finally:
        page.load().search(name)
        if page.has_row(name):
            page.delete(name)


def test_add_author_cancel(page):
    """Bảng 29 – ngoại lệ 5.1: bấm Hủy → đóng popup, không thêm."""
    before = page.total()
    dialog = page.open_add()
    page.fill_form(name=files.unique("Tác giả hủy"), bio="Không lưu")
    page.cancel(dialog)
    page.wait_modal_closed(page.ADD_TITLE)
    assert page.total() == before


def test_add_author_wrong_image_type(page):
    """Bảng 29 – ngoại lệ 6.1: chọn file không phải JPG/PNG/WebP."""
    page.open_add()
    page.fill_form(avatar=files.text_file("nguyen-ngoc-tu.pdf"))
    page.wait_text("Ảnh phải là định dạng JPG, PNG hoặc WebP")
    assert page.is_visible(page.NAME), "Popup phải được giữ nguyên"


def test_add_author_image_too_large(page):
    """Bảng 29 – ngoại lệ 6.2: ảnh lớn hơn 5 MB."""
    page.open_add()
    page.fill_form(avatar=files.oversized_file("anh-qua-lon.png", 5))
    page.wait_text("Ảnh không được lớn hơn 5 MB")


def test_add_author_empty_fields(page):
    """Bảng 29 – ngoại lệ 6.3: bỏ trống ảnh, tên, tiểu sử."""
    dialog = page.open_add()
    page.submit(dialog, "Thêm tác giả")
    page.wait_text("Chọn ảnh tác giả")
    assert page.field_error("author-name") == "Nhập tên tác giả"
    assert page.field_error("author-bio") == "Nhập tiểu sử tác giả"
    assert page.is_visible(page.NAME), "Popup phải được giữ nguyên"


@pytest.mark.destructive
def test_update_author(page, new_author):
    """Bảng 30 – luồng chính: sửa tiểu sử, giữ ảnh → thông báo và tiểu sử mới trong bảng."""
    new_bio = "Tác giả của nhiều cuốn sách hay về giao tiếp và diễn thuyết trước đám đông"
    page.search(new_author)
    dialog = page.open_edit(new_author)
    assert page.visible(page.NAME).get_attribute("value") == new_author
    page.fill_form(bio=new_bio)
    page.submit(dialog, "Lưu thay đổi")
    page.wait_toast(f"Đã cập nhật tác giả “{new_author}”")
    page.wait_text(new_bio)


@pytest.mark.destructive
def test_update_author_empty_name(page, new_author):
    """Bảng 30 – ngoại lệ 4.3: xóa trắng tên → “Nhập tên tác giả”, giữ popup."""
    page.search(new_author)
    dialog = page.open_edit(new_author)
    page.fill_form(name="")
    page.submit(dialog, "Lưu thay đổi")
    assert page.field_error("author-name") == "Nhập tên tác giả"


@pytest.mark.destructive
def test_delete_author(page, new_author):
    """Bảng 31 – luồng chính: xóa tác giả chưa gán cho sách → thông báo, dòng biến mất."""
    page.search(new_author)
    page.delete(new_author)
    page.wait_toast(f"Đã xóa tác giả “{new_author}”")
    page.wait().until(lambda d: not page.has_row(new_author))


@pytest.mark.destructive
def test_delete_author_cancel(page, new_author):
    """Bảng 31 – ngoại lệ 3.1: bấm Hủy → không xóa."""
    page.search(new_author)
    page.delete(new_author, confirm=False)
    page.wait_modal_closed(page.DELETE_TITLE)
    assert page.has_row(new_author)


def test_delete_author_assigned_to_book(page, config):
    """Bảng 31 – ngoại lệ 4.1 / Bảng 60 ca 11: tác giả đang gán cho sách → báo lỗi, vẫn còn trong bảng."""
    name = config.assigned_author
    page.search(name)
    page.delete(name)
    dialog = page.app_dialog()
    assert "Tác giả đang được gán cho sách" in dialog.text
    page.click_button("Đã hiểu", within=dialog)
    assert page.has_row(name)


def test_search_author(page, config):
    """Bảng 32 – luồng chính: tìm theo tên → chỉ còn tác giả khớp."""
    keyword = config.assigned_author.split()[-1].lower()     # "carnegie"
    page.search(keyword)
    assert page.has_row(config.assigned_author)
    assert page.total() >= 1


def test_search_author_no_result(page):
    """Bảng 32 – ngoại lệ 2.1: không khớp → thông báo rỗng, bấm Xóa bộ lọc → hiện lại toàn bộ."""
    total = page.total()
    page.search("xyzkhongtontai")
    page.wait_text("Không có tác giả nào khớp từ khóa")
    assert page.has_text("Thử một từ khóa khác hoặc xóa bộ lọc")
    page.clear_filter()
    page.wait().until(lambda d: page.total() == total)
