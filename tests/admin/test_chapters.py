"""UC Quản lý chương và audio: thêm chương (Bảng 23), sửa tiêu đề/thứ tự (Bảng 24), hiệu đính (Bảng 25),
tạo audio bằng AI (Bảng 26), tải lên audio (Bảng 27), xóa chương (Bảng 28), xuất bản (Bảng 20).

Mọi test làm việc trên một chương mới do test tự tạo trong sách ADMIN_BOOK_TITLE và xóa chương đó khi xong,
nên các chương có sẵn của sách không bị thay đổi."""
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from pages.base_page import SELECT_ALL
from pages.book_pages import BookDetailAdminPage, ManageBookPage
from utils import files

pytestmark = [pytest.mark.admin, pytest.mark.destructive]

EDITOR = (By.XPATH, "//*[@contenteditable='true']")


@pytest.fixture
def detail(admin, driver, config) -> BookDetailAdminPage:
    admin.go("books")
    books = ManageBookPage(driver, config).load().search(config.admin_book)
    return books.open_detail(config.admin_book)


@pytest.fixture
def new_chapter(detail):
    """Thêm một chương rỗng (đang được chọn trong khu soạn thảo); xóa chương đó sau test."""
    title = files.unique("Lời kết")
    detail.add_chapter(title)
    detail.visible(detail.chapter_item(title))
    state = {"title": title}
    yield state
    detail.driver.refresh()
    detail.wait_loaded()
    if detail.is_visible(detail.chapter_item(state["title"]), timeout=3):
        detail.select_chapter(state["title"])
        detail.delete_current_chapter()


def type_into_editor(detail: BookDetailAdminPage, text: str):
    editor = detail.visible(EDITOR)
    detail.click(editor)
    editor.send_keys(SELECT_ALL, Keys.END)
    editor.send_keys(text)


def test_add_chapter(detail):
    """Bảng 23: Thêm chương → thứ tự điền sẵn = lớn nhất + 1, danh sách tăng 1, chương mới được mở."""
    before = detail.chapter_count()
    title = files.unique("Lời kết")
    try:
        suggested = detail.add_chapter(title)
        assert suggested.isdigit()
        detail.wait().until(lambda d: detail.chapter_count() == before + 1)
        detail.visible(detail.chapter_item(title))
        detail.visible(detail.SAVE_STATE)
    finally:
        detail.driver.refresh()
        detail.wait_loaded()
        if detail.is_visible(detail.chapter_item(title), timeout=3):
            detail.select_chapter(title)
            detail.delete_current_chapter()
    detail.wait().until(lambda d: detail.chapter_count() == before)


def test_rename_chapter(detail, new_chapter):
    """Bảng 24: đổi tiêu đề chương → tiêu đề mới ở danh sách chương và khu soạn thảo."""
    renamed = new_chapter["title"] + " (sửa)"
    old = detail.rename_current_chapter(renamed)
    assert old == new_chapter["title"]
    new_chapter["title"] = renamed
    detail.visible(detail.chapter_item(renamed))


def test_edit_chapter_content(detail, new_chapter):
    """Bảng 25: sửa nội dung → nhãn “Chưa lưu”; Ctrl+S → “Đã lưu”."""
    type_into_editor(detail, "Đoạn văn do kiểm thử tự động thêm vào.")
    detail.wait_text("Chưa lưu")
    detail.visible(EDITOR).send_keys(SELECT_ALL, "s")
    detail.wait_text("Đã lưu", timeout=30)


def test_audio_for_empty_chapter(detail, new_chapter):
    """Bảng 60 ca 5: chương chưa có nội dung → bảng âm thanh cảnh báo không tạo được audio."""
    detail.open_audio_panel()
    detail.wait_text("Chương chưa có nội dung văn bản để tạo audio.")
    assert detail.has_text("Audio được tạo từ nội dung văn bản đã lưu của chương.")
    for speed in ["0.75x", "Chuẩn", "1.25x", "1.5x"]:
        assert detail.has_text(speed), f"Thiếu nút tốc độ {speed}"


@pytest.mark.slow
def test_upload_audio(detail, new_chapter):
    """Bảng 27: Upload audio (file WAV) → gán cho chương, hiện trình phát audio của chương."""
    detail.open_audio_panel()
    detail.upload_audio(files.wav_audio("chuong-3.wav", seconds=3))
    detail.wait_toast("Đã tải audio lên cho chương", timeout=60)
    detail.visible(detail.CHAPTER_AUDIO, 30)


@pytest.mark.slow
@pytest.mark.tts
def test_generate_audio_with_ai(detail, new_chapter):
    """Bảng 26 / Bảng 60 ca 6: chương có nội dung → Tạo audio (Chuẩn) → “Đang tạo audio...” → audio sẵn sàng
    tự cập nhật không cần tải lại trang. Cần VM tts-worker đang chạy."""
    type_into_editor(detail, "Xin chào, đây là đoạn văn ngắn để kiểm thử tạo audio.")
    detail.visible(EDITOR).send_keys(SELECT_ALL, "s")
    detail.wait_text("Đã lưu", timeout=30)
    detail.open_audio_panel()
    detail.generate_audio("Chuẩn")
    detail.wait_toast("Đã gửi yêu cầu tạo audio")
    detail.visible(detail.CHAPTER_AUDIO, timeout=600)


def test_delete_chapter(detail, new_chapter):
    """Bảng 28: Xóa chương → popup xác nhận, chương biến mất, số chương giảm 1."""
    before = detail.chapter_count()
    detail.delete_current_chapter()
    detail.wait().until(lambda d: detail.chapter_count() == before - 1)
    assert not detail.is_visible(detail.chapter_item(new_chapter["title"]))


@pytest.mark.slow
def test_publish_requires_audio_for_every_chapter(detail, new_chapter, driver, config):
    """Bảng 20 / Bảng 60 ca 7: sách còn chương chưa có audio → không đăng xuất bản được.
    Xóa chương thiếu audio rồi Đăng xuất bản lại → trạng thái “Đã xuất bản”."""
    title = config.admin_book
    books = ManageBookPage(driver, config)
    books.load().search(title)
    was_published = "Đã xuất bản" in books.status_of(title)
    if was_published:
        books.choose_action(title, "Gỡ xuất bản")
        books.wait().until(lambda d: "Chưa xuất bản" in books.status_of(title))
    try:
        books.choose_action(title, "Đăng xuất bản")
        books.wait_text("Sách vẫn còn chương thiếu audio nên không thể đăng bán")
    finally:
        # Xóa chương rỗng rồi trả sách về trạng thái ban đầu
        detail = books.load().search(title).open_detail(title)
        detail.select_chapter(new_chapter["title"])
        detail.delete_current_chapter()
        if was_published:
            books.load().search(title)
            books.choose_action(title, "Đăng xuất bản")
            books.wait().until(lambda d: "Đã xuất bản" in books.status_of(title))
