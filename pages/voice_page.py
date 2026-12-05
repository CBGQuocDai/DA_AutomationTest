"""Quản lý giọng đọc (Bảng 37-41)."""
from selenium.webdriver.common.by import By

from pages.base_page import button, placeholder, xq
from pages.catalog_pages import CatalogPage


class VoicePage(CatalogPage):
    PATH = "/admin/manage-voice"
    SEARCH_PLACEHOLDER = "Tìm theo tên giọng..."
    UNIT = "giọng đọc"
    ADD_LABEL = "Thêm giọng mới"
    ADD_TITLE = "Thêm giọng đọc mới"
    EDIT_TITLE = "Cập nhật giọng đọc"
    DELETE_TITLE = "Xóa giọng đọc"

    NAME = placeholder("VD: Giọng nam Hà Nội, Giọng nữ ngọt ngào...")
    DESCRIPTION = placeholder("Mô tả đặc điểm giọng đọc (VD: Giọng đọc truyền cảm, ấm áp...)")
    TRANSCRIPT = placeholder("Không bắt buộc. Nhập đúng từng chữ được đọc trong file mẫu")
    AUDIO = (By.ID, "voice-modal-audio")
    PLAYER_BAR_CLOSE = (By.XPATH, "//*[@title='Đóng trình phát']")

    def fill_form(self, name: str | None = None, description: str | None = None,
                  audio: str | None = None, transcript: str | None = None):
        if name is not None:
            self.fill(self.NAME, name)
        if description is not None:
            self.fill(self.DESCRIPTION, description)
        if audio is not None:
            self.upload(self.AUDIO, audio)
        if transcript is not None:
            self.fill(self.TRANSCRIPT, transcript)

    def add(self, name: str, description: str, audio: str, transcript: str = ""):
        dialog = self.open_add()
        self.fill_form(name, description, audio, transcript)
        self.submit(dialog, "Tạo giọng đọc")
        return dialog

    # Giọng đọc dùng menu ⋮ (Sửa / Xóa) thay cho 2 nút riêng
    def open_menu(self, name: str):
        self.click((By.XPATH, f"//tbody/tr[.//*[normalize-space()={xq(name)}]]//button[@aria-label='Mở menu thao tác']"))

    def open_edit(self, name: str):
        self.open_menu(name)
        self.click(button("Sửa"))
        return self.modal(self.EDIT_TITLE)

    def delete(self, name: str, confirm: bool = True):
        self.open_menu(name)
        self.click(button("Xóa"))
        dialog = self.modal(self.DELETE_TITLE)
        self.click_button("Xóa" if confirm else "Hủy", within=dialog)
        return dialog

    # ---- Nghe thử (Bảng 38) ----
    def play_button(self, name: str, label: str):
        return By.XPATH, (f"//tbody/tr[.//*[normalize-space()={xq(name)}]]"
                          f"//button[contains(normalize-space(), {xq(label)})]")

    def play(self, name: str):
        self.click(self.play_button(name, "Nghe thử"))
