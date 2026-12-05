"""UC Quản lý giọng đọc: thêm (Bảng 37), nghe thử (Bảng 38), cập nhật (Bảng 39), xóa (Bảng 40), tìm kiếm (Bảng 41)."""
import pytest

from pages.voice_page import VoicePage
from utils import files

pytestmark = pytest.mark.admin


@pytest.fixture
def page(admin, driver, config) -> VoicePage:
    admin.go("voices")
    return VoicePage(driver, config).load()


@pytest.fixture
def new_voice(page):
    """Tạo một giọng đọc mẫu (file WAV sinh tự động); xóa đi sau khi test xong."""
    name = files.unique("Giọng nam")
    page.add(name, "Giọng cao và ấm", files.wav_audio("giong-nam.wav"), "Xin chào")
    page.wait_toast(f"Đã thêm giọng đọc “{name}”", timeout=60)
    yield name
    page.load().search(name)
    if page.has_row(name):
        page.delete(name)


@pytest.mark.destructive
@pytest.mark.slow
def test_add_voice(page):
    """Bảng 37 – luồng chính: thêm giọng đọc → thông báo, dòng đầu bảng, số lượng tăng 1."""
    before = page.total()
    name = files.unique("Giọng nam")
    try:
        page.add(name, "Giọng cao và ấm", files.wav_audio("giong-nam.wav"), "Xin chào")
        page.wait_toast(f"Đã thêm giọng đọc “{name}”", timeout=60)
        page.wait().until(lambda d: page.total() == before + 1)
        assert name in page.visible(("xpath", "//tbody/tr[1]")).text
    finally:
        page.load().search(name)
        if page.has_row(name):
            page.delete(name)


def test_add_voice_cancel(page):
    """Bảng 37 – ngoại lệ 5.1: bấm Hủy → không thêm."""
    before = page.total()
    dialog = page.open_add()
    page.fill_form(name=files.unique("Giọng hủy"))
    page.cancel(dialog)
    page.wait_modal_closed(page.ADD_TITLE)
    assert page.total() == before


def test_add_voice_empty_name(page):
    """Bảng 37 – ngoại lệ 6.1: bỏ trống tên → ô Tên giọng đọc báo cần điền, giữ popup."""
    dialog = page.open_add()
    page.fill_form(audio=files.wav_audio("giong-nam.wav"))
    page.submit(dialog, "Tạo giọng đọc")
    name_input = page.visible(page.NAME)
    assert name_input.get_attribute("validationMessage"), "Trình duyệt phải báo ô tên bắt buộc"
    assert page.is_visible(page.NAME)


def test_add_voice_missing_audio(page):
    """Bảng 37 – ngoại lệ 6.2: chưa chọn file mẫu → “Vui lòng chọn file audio mẫu”."""
    dialog = page.open_add()
    page.fill_form(name=files.unique("Giọng thiếu file"))
    page.submit(dialog, "Tạo giọng đọc")
    alert = page.app_dialog()
    assert "Vui lòng chọn file audio mẫu" in alert.text
    page.click_button("Đã hiểu", within=alert)
    assert page.is_visible(page.NAME), "Popup thêm giọng phải được giữ nguyên"


@pytest.mark.slow
def test_add_voice_wrong_format(page):
    """Bảng 37 – ngoại lệ 6.3: file mẫu không phải MP3/WAV → “Hệ thống chỉ hỗ trợ định dạng mp3 và wav”."""
    dialog = page.open_add()
    page.fill_form(name=files.unique("Giọng m4a"), audio=files.text_file("giong-nam.m4a"))
    page.submit(dialog, "Tạo giọng đọc")
    alert = page.app_dialog(timeout=30)
    assert "chỉ hỗ trợ định dạng mp3 và wav" in alert.text


@pytest.mark.slow
def test_add_voice_file_too_large(page):
    """Bảng 37 – ngoại lệ 6.4: file mẫu lớn hơn 10 MB."""
    dialog = page.open_add()
    page.fill_form(name=files.unique("Giọng quá lớn"), audio=files.oversized_file("giong-qua-lon.wav", 10))
    page.submit(dialog, "Tạo giọng đọc")
    alert = page.app_dialog(timeout=30)
    assert "không được lớn hơn 10MB" in alert.text


@pytest.mark.destructive
@pytest.mark.slow
def test_play_voice_sample(page, new_voice):
    """Bảng 38 – luồng chính: Nghe thử → “Đang phát” + thanh phát; bấm lại → “Tiếp tục”."""
    page.search(new_voice)
    page.play(new_voice)
    page.visible(page.play_button(new_voice, "Đang phát"))
    assert page.is_visible(page.PLAYER_BAR_CLOSE), "Phải hiện thanh phát ở cuối bảng"
    page.click(page.play_button(new_voice, "Đang phát"))
    page.visible(page.play_button(new_voice, "Tiếp tục"))


@pytest.mark.destructive
@pytest.mark.slow
def test_update_voice(page, new_voice):
    """Bảng 39 – luồng chính: đổi tên, giữ file mẫu → thông báo và tên mới."""
    renamed = new_voice + " trầm"
    page.search(new_voice)
    dialog = page.open_edit(new_voice)
    assert page.visible(page.NAME).get_attribute("value") == new_voice
    page.fill_form(name=renamed)
    page.submit(dialog, "Lưu thay đổi")
    page.wait_toast(f"Đã cập nhật giọng đọc “{renamed}”", timeout=30)
    page.search(renamed)
    assert page.has_row(renamed)
    page.delete(renamed)                      # dọn luôn vì fixture chỉ biết tên cũ
    page.wait_toast(f"Đã xóa giọng đọc “{renamed}”")


@pytest.mark.destructive
@pytest.mark.slow
def test_delete_voice(page, new_voice):
    """Bảng 40 – luồng chính: xóa giọng chưa gán cho sách."""
    page.search(new_voice)
    page.delete(new_voice)
    page.wait_toast(f"Đã xóa giọng đọc “{new_voice}”")
    page.wait().until(lambda d: not page.has_row(new_voice))


def test_delete_voice_assigned_to_book(page, config):
    """Bảng 40 – ngoại lệ 6.1: giọng đang gán cho sách → báo lỗi, vẫn còn trong bảng."""
    name = config.assigned_voice
    page.search(name)
    page.delete(name)
    dialog = page.app_dialog()
    assert "Giọng đọc đang được gán cho sách" in dialog.text
    page.click_button("Đã hiểu", within=dialog)
    assert page.has_row(name)


def test_search_voice(page, config):
    """Bảng 41 – luồng chính: tìm “nam” → chỉ còn các giọng có chữ “nam”."""
    page.search("nam")
    rows = page.all_visible(("xpath", "//tbody/tr"))
    assert rows and all("nam" in r.text.lower() for r in rows)


def test_search_voice_no_result(page):
    """Bảng 41 – ngoại lệ 2.1: không khớp → “Không tìm thấy giọng đọc phù hợp”, Xóa bộ lọc → danh sách đầy đủ."""
    total = page.total()
    page.search("xyzkhongtontai")
    page.wait_text("Không tìm thấy giọng đọc phù hợp")
    assert page.has_text("Thử tìm kiếm với từ khóa khác")
    page.clear_filter()
    page.wait().until(lambda d: page.total() == total)
