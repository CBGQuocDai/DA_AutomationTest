"""UC Quản lý thể loại: thêm (Bảng 33), cập nhật (Bảng 34), xóa (Bảng 35), tìm kiếm (Bảng 36)."""
import pytest

from pages.catalog_pages import CategoryPage
from utils import files

pytestmark = pytest.mark.admin


@pytest.fixture
def page(admin, driver, config) -> CategoryPage:
    admin.go("categories")
    return CategoryPage(driver, config).load()


@pytest.fixture
def new_category(page):
    """Tạo một thể loại mẫu; xóa đi sau khi test xong (nếu test chưa tự xóa)."""
    name = files.unique("Trinh thám")
    page.add(name, "Truyện phá án, điều tra và suy luận")
    page.wait_toast(f"Đã thêm thể loại “{name}”")
    yield name
    page.load().search(name)
    if page.has_row(name):
        page.delete(name)


@pytest.mark.destructive
def test_add_category(page):
    """Bảng 33 – luồng chính: thêm thể loại → thông báo, nằm ở dòng đầu, số lượng tăng 1."""
    before = page.total()
    name = files.unique("Trinh thám")
    try:
        page.add(name, "Truyện phá án, điều tra và suy luận")
        page.wait_toast(f"Đã thêm thể loại “{name}”")
        page.wait().until(lambda d: page.total() == before + 1)
        first_row = page.visible(("xpath", "//tbody/tr[1]"))
        assert name in first_row.text, "Thể loại mới nhất phải ở dòng đầu bảng"
    finally:
        page.load().search(name)
        if page.has_row(name):
            page.delete(name)


def test_add_category_cancel(page):
    """Bảng 33 – ngoại lệ 5.1: bấm Hủy → không thêm."""
    before = page.total()
    dialog = page.open_add()
    page.fill_form(name=files.unique("Thể loại hủy"))
    page.cancel(dialog)
    page.wait_modal_closed(page.ADD_TITLE)
    assert page.total() == before


def test_add_category_empty_name(page):
    """Bảng 33 – ngoại lệ 6.1: bỏ trống tên → “Nhập tên thể loại”."""
    dialog = page.open_add()
    page.submit(dialog, "Thêm thể loại")
    assert page.field_error("category-name") == "Nhập tên thể loại"


def test_add_category_duplicate_name(page, config):
    """Bảng 33 – ngoại lệ 6.2: tên đã tồn tại → “Tên thể loại đã tồn tại”, giữ dữ liệu đang nhập."""
    dialog = page.open_add()
    page.fill_form(name=config.assigned_category, description="Trùng tên")
    page.submit(dialog, "Thêm thể loại")
    page.wait_text("Tên thể loại đã tồn tại")
    assert page.visible(page.NAME).get_attribute("value") == config.assigned_category


@pytest.mark.destructive
def test_update_category(page, new_category):
    """Bảng 34 – luồng chính: đổi tên → thông báo và tên mới trong bảng."""
    renamed = new_category + " (sửa)"
    page.search(new_category)
    dialog = page.open_edit(new_category)
    page.fill_form(name=renamed)
    page.submit(dialog, "Lưu thay đổi")
    page.wait_toast(f"Đã cập nhật thể loại “{renamed}”")
    page.wait().until(lambda d: page.has_row(renamed))
    # đổi lại tên cũ để fixture dọn được
    dialog = page.open_edit(renamed)
    page.fill_form(name=new_category)
    page.submit(dialog, "Lưu thay đổi")
    page.wait_toast(f"Đã cập nhật thể loại “{new_category}”")


@pytest.mark.destructive
def test_update_category_duplicate_name(page, new_category, config):
    """Bảng 34 – ngoại lệ 4.2: đổi sang tên của thể loại khác → “Tên thể loại đã tồn tại”."""
    page.search(new_category)
    dialog = page.open_edit(new_category)
    page.fill_form(name=config.assigned_category)
    page.submit(dialog, "Lưu thay đổi")
    page.wait_text("Tên thể loại đã tồn tại")


@pytest.mark.destructive
def test_delete_category(page, new_category):
    """Bảng 35 – luồng chính: xóa thể loại chưa gán cho sách."""
    page.search(new_category)
    page.delete(new_category)
    page.wait_toast(f"Đã xóa thể loại “{new_category}”")
    page.wait().until(lambda d: not page.has_row(new_category))


def test_delete_category_assigned_to_book(page, config):
    """Bảng 35 – ngoại lệ 4.1: thể loại đang gán cho sách → báo lỗi, vẫn còn trong bảng."""
    name = config.assigned_category
    page.search(name)
    page.delete(name)
    dialog = page.app_dialog()
    assert "Thể loại đang được gán cho sách" in dialog.text
    page.click_button("Đã hiểu", within=dialog)
    assert page.has_row(name)


def test_search_category(page):
    """Bảng 36 – luồng chính: tìm theo tên hoặc mô tả."""
    page.search("triết")
    assert page.has_row("Triết học")


def test_search_category_no_result(page):
    """Bảng 36 – ngoại lệ 2.1: không khớp → thông báo rỗng, Xóa bộ lọc → danh sách đầy đủ."""
    total = page.total()
    page.search("xyzkhongtontai")
    page.wait_text("Không có thể loại nào khớp từ khóa")
    page.clear_filter()
    page.wait().until(lambda d: page.total() == total)
