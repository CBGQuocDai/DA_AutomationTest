"""UC Đăng nhập (Bảng 7) và Đăng ký tài khoản (Bảng 11) của khách hàng."""
import uuid

import pytest

from pages.auth_pages import CustomerLoginPage, CustomerRegisterPage

pytestmark = pytest.mark.customer


class TestCustomerLogin:
    def test_login_success(self, driver, config):
        """Bảng 7 – luồng chính: đúng email, mật khẩu → về trang chủ."""
        page = CustomerLoginPage(driver, config).load()
        assert page.is_visible(page.REGISTER_LINK), "Màn hình đăng nhập phải có liên kết Đăng ký"
        page.login(config.customer_email, config.customer_password).wait_logged_in()
        assert driver.execute_script("return !!localStorage.getItem('da_access_token')"), "Chưa lưu token"

    def test_login_wrong_password(self, driver, config):
        """Bảng 7 – ngoại lệ 4.1 / Bảng 60 ca 2: sai mật khẩu → “Email hoặc mật khẩu không đúng”."""
        page = CustomerLoginPage(driver, config).load()
        page.login(config.customer_email, "SaiMatKhau123")
        page.wait_text("Email hoặc mật khẩu không đúng")
        assert "/customer/login" in page.path

    def test_login_empty_fields(self, driver, config):
        """Bỏ trống email và mật khẩu → báo lỗi ngay dưới ô, không gửi yêu cầu."""
        page = CustomerLoginPage(driver, config).load()
        page.login("", "")
        page.wait_text("Vui lòng nhập địa chỉ email")
        assert page.has_text("Vui lòng nhập mật khẩu")


class TestCustomerRegister:
    @staticmethod
    def _new_email() -> str:
        return f"autotest.{uuid.uuid4().hex[:8]}@example.com"

    @pytest.mark.destructive
    def test_register_success(self, driver, config):
        """Bảng 11 – luồng chính: đăng ký tài khoản mới → được đăng nhập và về trang chủ.

        Mỗi lần chạy tạo một tài khoản autotest.xxxx@example.com (hệ thống chưa có chức năng xóa tài khoản)."""
        page = CustomerRegisterPage(driver, config).load()
        page.register("Nguyễn Việt Pháp", self._new_email(), "abcd1234")
        page.wait().until(lambda d: page.path.rstrip("/").split("?")[0] == "/customer")

    def test_register_from_login_link(self, driver, config):
        """Bảng 11 bước 1: từ màn hình đăng nhập chọn “Đăng ký” → form đăng ký."""
        login = CustomerLoginPage(driver, config).load()
        login.click(login.REGISTER_LINK)
        login.wait_url_contains("/customer/register")
        register = CustomerRegisterPage(driver, config)
        assert register.is_visible(register.FULL_NAME, timeout=5)

    def test_register_empty_full_name(self, driver, config):
        """Bảng 11 – ngoại lệ 4.1: bỏ trống họ tên."""
        page = CustomerRegisterPage(driver, config).load()
        page.register("", self._new_email(), "abcd1234")
        page.wait_text("Vui lòng nhập họ và tên của bạn")

    def test_register_invalid_email(self, driver, config):
        """Bảng 11 – ngoại lệ 4.2: email sai định dạng."""
        page = CustomerRegisterPage(driver, config).load()
        page.register("Nguyễn Việt Pháp", "vietphap123", "abcd1234")
        page.wait_text("Email không hợp lệ")

    def test_register_short_password(self, driver, config):
        """Bảng 11 – ngoại lệ 4.3: mật khẩu ngắn hơn 6 ký tự."""
        page = CustomerRegisterPage(driver, config).load()
        page.register("Nguyễn Việt Pháp", self._new_email(), "abc1")
        page.wait_text("Mật khẩu phải có ít nhất 6 ký tự")

    def test_register_existing_email(self, driver, config):
        """Bảng 11 – ngoại lệ 4.4 / Bảng 60 ca 1: email đã có tài khoản → “Email đã tồn tại”."""
        page = CustomerRegisterPage(driver, config).load()
        page.register("Nguyễn Việt Pháp", config.customer_email, "abcd1234")
        page.wait_text("Email đã tồn tại")
        assert "/customer/register" in page.path
