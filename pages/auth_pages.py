"""Đăng nhập, đăng ký (khách hàng) và đăng nhập, đổi mật khẩu, đăng xuất (quản trị)."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage, button, placeholder, xq

SUBMIT = (By.XPATH, "//form//button[@type='submit']")


class CustomerLoginPage(BasePage):
    PATH = "/customer/login"
    EMAIL = placeholder("Nhập địa chỉ email của bạn")
    PASSWORD = placeholder("••••••••")
    REGISTER_LINK = (By.XPATH, "//a[normalize-space()='Đăng ký ngay']")

    def load(self):
        self.open(self.PATH)
        self.visible(self.EMAIL)
        return self

    def login(self, email: str, password: str):
        self.fill(self.EMAIL, email)
        self.fill(self.PASSWORD, password)
        self.click(SUBMIT)
        return self

    def wait_logged_in(self):
        """Đăng nhập xong hệ thống chuyển về trang chủ /customer."""
        self.wait().until(lambda d: self.path.rstrip("/").split("?")[0] == "/customer")
        return self


class CustomerRegisterPage(BasePage):
    PATH = "/customer/register"
    EMAIL = placeholder("Nhập địa chỉ email của bạn")
    FULL_NAME = placeholder("Nhập họ và tên đầy đủ của bạn")
    PASSWORD = placeholder("Tối thiểu 6 ký tự")

    def load(self):
        self.open(self.PATH)
        self.visible(self.FULL_NAME)
        return self

    def register(self, full_name: str, email: str, password: str):
        self.fill(self.FULL_NAME, full_name)
        self.fill(self.EMAIL, email)
        self.fill(self.PASSWORD, password)
        self.click(SUBMIT)
        return self


class AdminLoginPage(BasePage):
    PATH = "/admin/login"
    TITLE = (By.XPATH, "//h1[normalize-space()='Đăng nhập Quản trị']")
    EMAIL = (By.ID, "email")
    PASSWORD = (By.ID, "password")
    EMAIL_ERROR = (By.ID, "email-error")
    PASSWORD_ERROR = (By.ID, "password-error")
    GENERAL_ERROR = (By.XPATH, "//form//*[@role='alert']")

    def load(self):
        self.open(self.PATH)
        self.visible(self.TITLE)
        return self

    def login(self, email: str, password: str):
        self.fill(self.EMAIL, email)
        self.fill(self.PASSWORD, password)
        self.click(SUBMIT)
        return self

    def wait_logged_in(self):
        """Đăng nhập quản trị xong thì chuyển đến trang Thống kê."""
        self.wait_url_contains("/admin/statistics")
        return self


class AdminLayout(BasePage):
    """Thanh bên của trang quản trị."""

    MENU = {
        "statistics": "Thống kê",
        "books": "Quản lý sách",
        "authors": "Quản lý tác giả",
        "categories": "Quản lý thể loại",
        "voices": "Quản lý giọng nói",
    }

    def go(self, menu: str):
        label = self.MENU[menu]
        self.click((By.XPATH, f"//nav//a[normalize-space()={xq(label)}]"))
        return self

    def logout(self):
        self.click(button("Đăng xuất"))
        self.wait_url_contains("/admin/login")
        return self

    # ---- Đổi mật khẩu (Bảng 9) ----
    CURRENT = (By.ID, "admin-password-current")
    NEXT = (By.ID, "admin-password-next")
    CONFIRM = (By.ID, "admin-password-confirm")

    def open_change_password(self):
        self.click((By.XPATH, "//nav//button[normalize-space()='Đổi mật khẩu']"))
        return self.modal("Đổi mật khẩu")

    def change_password(self, current: str, new: str, confirm: str):
        dialog = self.modal("Đổi mật khẩu")
        self.fill(self.CURRENT, current)
        self.fill(self.NEXT, new)
        self.fill(self.CONFIRM, confirm)
        self.click_button("Đổi mật khẩu", within=dialog)
        return dialog

    def field_error(self, field_id: str) -> str:
        return self.visible((By.ID, f"{field_id}-error")).text
