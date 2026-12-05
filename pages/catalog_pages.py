"""Quản lý tác giả và quản lý thể loại: cùng một kiểu trang (ô tìm, bảng, popup thêm/sửa, popup xóa)."""
import re

from selenium.webdriver.common.by import By

from pages.base_page import BasePage, aria, button, placeholder, xq

SEARCH_DEBOUNCE = 0.6  # giao diện tự lọc sau ~0,3 giây kể từ lần gõ cuối


class CatalogPage(BasePage):
    PATH = ""
    SEARCH_PLACEHOLDER = ""
    UNIT = ""            # "tác giả" | "thể loại" — dùng trong dòng đếm "18 tác giả"
    ADD_LABEL = ""       # nút mở popup và nút xác nhận trong popup
    ADD_TITLE = ""
    EDIT_TITLE = ""
    DELETE_TITLE = ""
    NAME_INPUT = (By.ID, "")

    def load(self):
        self.open(self.PATH)
        self.visible(placeholder(self.SEARCH_PLACEHOLDER))
        self.wait_loaded()
        return self

    def wait_loaded(self):
        self.visible(self.COUNT)
        return self

    # ---- Danh sách ----
    @property
    def COUNT(self):
        return By.XPATH, f"//span[@aria-live='polite'][contains(normalize-space(), {xq(self.UNIT)})]"

    def total(self) -> int:
        text = self.visible(self.COUNT).text
        return int(re.search(r"\d+", text.replace(".", "")).group())

    def row(self, name: str):
        """Dòng của bảng có ô tên đúng bằng name."""
        return By.XPATH, f"//tbody/tr[.//*[normalize-space()={xq(name)}]]"

    def has_row(self, name: str) -> bool:
        return self.is_visible(self.row(name))

    def search(self, keyword: str):
        before = self.visible(self.COUNT).text
        self.fill(placeholder(self.SEARCH_PLACEHOLDER), keyword)
        self.pause(SEARCH_DEBOUNCE)
        try:
            self.wait(5).until(lambda d: self.visible(self.COUNT).text != before)
        except Exception:
            pass  # số lượng có thể không đổi (từ khóa khớp toàn bộ)
        return self

    def clear_filter(self):
        self.click(button("Xóa bộ lọc"))
        return self

    # ---- Popup thêm / sửa ----
    def open_add(self):
        self.click(button(self.ADD_LABEL))
        return self.modal(self.ADD_TITLE)

    def open_edit(self, name: str):
        self.click(aria(f"Sửa {name}"))
        return self.modal(self.EDIT_TITLE)

    def submit(self, dialog, label: str):
        self.click_button(label, within=dialog)

    def cancel(self, dialog):
        self.click_button("Hủy", within=dialog)

    def field_error(self, field_id: str) -> str:
        return self.visible((By.ID, f"{field_id}-error")).text

    # ---- Xóa ----
    def delete(self, name: str, confirm: bool = True):
        self.click(aria(f"Xóa {name}"))
        dialog = self.modal(self.DELETE_TITLE)
        self.click_button("Xóa" if confirm else "Hủy", within=dialog)
        return dialog


class AuthorPage(CatalogPage):
    PATH = "/admin/manage-author"
    SEARCH_PLACEHOLDER = "Tìm theo tên tác giả..."
    UNIT = "tác giả"
    ADD_LABEL = "Thêm tác giả"
    ADD_TITLE = "Thêm tác giả"
    EDIT_TITLE = "Sửa tác giả"
    DELETE_TITLE = "Xóa tác giả"
    AVATAR = (By.ID, "author-avatar")
    NAME = (By.ID, "author-name")
    BIO = (By.ID, "author-bio")

    def fill_form(self, avatar: str | None = None, name: str | None = None, bio: str | None = None):
        if avatar is not None:
            self.upload(self.AVATAR, avatar)
        if name is not None:
            self.fill(self.NAME, name)
        if bio is not None:
            self.fill(self.BIO, bio)

    def add(self, avatar: str, name: str, bio: str):
        dialog = self.open_add()
        self.fill_form(avatar, name, bio)
        self.submit(dialog, "Thêm tác giả")
        return dialog


class CategoryPage(CatalogPage):
    PATH = "/admin/manage-category"
    SEARCH_PLACEHOLDER = "Tìm theo tên hoặc mô tả..."
    UNIT = "thể loại"
    ADD_LABEL = "Thêm thể loại"
    ADD_TITLE = "Thêm thể loại"
    EDIT_TITLE = "Sửa thể loại"
    DELETE_TITLE = "Xóa thể loại"
    NAME = (By.ID, "category-name")
    DESCRIPTION = (By.ID, "category-description")

    def fill_form(self, name: str | None = None, description: str | None = None):
        if name is not None:
            self.fill(self.NAME, name)
        if description is not None:
            self.fill(self.DESCRIPTION, description)

    def add(self, name: str, description: str):
        dialog = self.open_add()
        self.fill_form(name, description)
        self.submit(dialog, "Thêm thể loại")
        return dialog
