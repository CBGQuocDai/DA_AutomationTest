"""UC Đăng nhập quản trị (Bảng 8), Đổi mật khẩu (Bảng 9), Đăng xuất (Bảng 10)."""
import pytest

from pages.auth_pages import AdminLayout, AdminLoginPage

pytestmark = pytest.mark.admin


class TestAdminLogin:
    def test_login_success(self, driver, config):
        """Bảng 8 – luồng chính: đăng nhập đúng → trang Thống kê."""
        page = AdminLoginPage(driver, config).load()
        page.login(config.admin_email, config.admin_password).wait_logged_in()

    def test_login_empty_fields(self, driver, config):
        """Bảng 8 – ngoại lệ 4.1: bỏ trống → “Nhập email”, “Nhập mật khẩu”, không gửi yêu cầu."""
        page = AdminLoginPage(driver, config).load()
        page.login("", "")
        assert page.visible(page.EMAIL_ERROR).text == "Nhập email"
        assert page.visible(page.PASSWORD_ERROR).text == "Nhập mật khẩu"
        assert "/admin/login" in page.path

    def test_login_wrong_password(self, driver, config):
        """Bảng 8 – ngoại lệ 4.2: sai mật khẩu → “Email hoặc mật khẩu không đúng”."""
        page = AdminLoginPage(driver, config).load()
        page.login(config.admin_email, "SaiMatKhau123")
        assert "Email hoặc mật khẩu không đúng" in page.visible(page.GENERAL_ERROR).text
        assert "/admin/login" in page.path

    def test_login_invalid_email_format(self, driver, config):
        """Bảng 8 – ngoại lệ 4.2: email sai định dạng cũng chỉ báo chung, không nói sai ở ô nào."""
        page = AdminLoginPage(driver, config).load()
        page.login("khong-phai-email", config.admin_password)
        assert "Email hoặc mật khẩu không đúng" in page.visible(page.GENERAL_ERROR).text


class TestChangePassword:
    def test_wrong_current_password(self, admin: AdminLayout):
        """Bảng 9 – ngoại lệ 4.1: mật khẩu hiện tại sai → “Mật khẩu không đúng”, giữ dữ liệu đã nhập."""
        admin.open_change_password()
        admin.change_password("SaiMatKhau1", "Admin2026", "Admin2026")
        admin.wait_text("Mật khẩu không đúng")
        assert admin.visible(admin.NEXT).get_attribute("value") == "Admin2026"

    def test_confirm_mismatch(self, admin: AdminLayout, config):
        """Bảng 9 – ngoại lệ 4.2: nhập lại không khớp."""
        admin.open_change_password()
        admin.change_password(config.admin_password, "Admin2026", "Admin2027")
        assert admin.field_error("admin-password-confirm") == "Hai lần nhập mật khẩu mới chưa khớp"

    @pytest.mark.parametrize("new_password, message", [
        ("Ab1", "Mật khẩu mới cần từ 8 đến 100 ký tự"),
        ("admin2026", "Mật khẩu mới phải có chữ thường, chữ hoa và chữ số"),
    ])
    def test_new_password_rule(self, admin: AdminLayout, config, new_password, message):
        """Bảng 9 – ngoại lệ 4.3: mật khẩu mới sai quy tắc."""
        admin.open_change_password()
        admin.change_password(config.admin_password, new_password, new_password)
        assert admin.field_error("admin-password-next") == message

    @pytest.mark.destructive
    def test_change_password_success(self, admin: AdminLayout, config):
        """Bảng 9 – luồng chính: đổi sang mật khẩu mới rồi đổi lại như cũ để không ảnh hưởng lần chạy sau."""
        temp_password = "Admin2026x"
        admin.open_change_password()
        dialog = admin.change_password(config.admin_password, temp_password, temp_password)
        admin.wait_text("Đã đổi mật khẩu")
        assert admin.has_text("Phiên hiện tại vẫn giữ nguyên")
        admin.click_button("Đóng", within=dialog)
        admin.wait_modal_closed("Đổi mật khẩu")

        # Trả lại mật khẩu cũ
        admin.open_change_password()
        dialog = admin.change_password(temp_password, config.admin_password, config.admin_password)
        admin.wait_text("Đã đổi mật khẩu")
        admin.click_button("Đóng", within=dialog)


class TestLogout:
    def test_logout(self, admin: AdminLayout, driver, config):
        """Bảng 10: đăng xuất → về trang đăng nhập; vào lại trang quản trị bị chặn."""
        admin.logout()
        driver.get(config.base_url + "/admin/statistics")
        AdminLoginPage(driver, config).wait_url_contains("/admin/login")
