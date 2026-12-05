"""UC Xem thống kê tổng quan và doanh thu (Bảng 42), sách và thể loại bán chạy theo kỳ (Bảng 43)."""
import pytest

from pages.statistics_page import StatisticsPage

pytestmark = pytest.mark.admin


@pytest.fixture
def page(admin, driver, config) -> StatisticsPage:
    return StatisticsPage(driver, config).wait_loaded()


def test_overview_is_default_tab(page):
    """Bảng 42 bước 1-2: sau đăng nhập mở trang Thống kê, tab “Tổng quan & doanh thu” mở sẵn."""
    assert page.find(page.tab("Tổng quan & doanh thu")).get_attribute("aria-selected") == "true"
    assert page.visible(page.LOADED_AT).text.startswith("Số liệu lúc")
    page.wait_text("12 tháng gần nhất")
    for block in ["Khách hàng", "Đánh giá trung bình", "Kho sách"]:
        assert page.has_text(block), f"Thiếu khối {block}"


def test_switch_revenue_range(page):
    """Bảng 42: bấm “6 tháng” → dòng tổng đổi sang “6 tháng gần nhất”; bấm lại “12 tháng”."""
    page.choose("6 tháng")
    page.wait_text("6 tháng gần nhất")
    page.choose("12 tháng")
    page.wait_text("12 tháng gần nhất")


def test_refresh(page):
    """Bảng 42: bấm Làm mới → số liệu được tải lại, dòng “Số liệu lúc ...” vẫn hiển thị."""
    page.refresh()
    page.wait_loaded()


def test_bestsellers_by_period(page):
    """Bảng 43: tab “Bán chạy theo kỳ” mặc định 30 ngày; chọn “Từ trước đến nay” → không so với kỳ trước."""
    page.open_tab("Bán chạy theo kỳ")
    default = page.find(("xpath", "//button[@aria-pressed][normalize-space()='30 ngày']"))
    assert default.get_attribute("aria-pressed") == "true"
    page.wait_text("lượt mua trong 30 ngày qua")
    assert page.has_text("Sách bán chạy")
    assert page.has_text("Thể loại được mua nhiều")

    page.choose("Từ trước đến nay")
    page.wait_text("lượt mua từ trước đến nay")
    assert not page.has_text("trước đó ("), "Kỳ “Từ trước đến nay” không có kỳ trước để so"
