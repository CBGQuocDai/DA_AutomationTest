"""Fixture dùng chung: trình duyệt, cấu hình, đăng nhập sẵn, chụp màn hình khi test lỗi."""
from pathlib import Path

import pytest
from selenium import webdriver

from pages.auth_pages import AdminLayout, AdminLoginPage, CustomerLoginPage
from utils.config import Config

REPORTS = Path(__file__).resolve().parent / "reports"


@pytest.fixture(scope="session")
def config() -> Config:
    return Config.load()


def _make_driver(config: Config):
    if config.browser == "firefox":
        options = webdriver.FirefoxOptions()
        if config.headless:
            options.add_argument("-headless")
        driver = webdriver.Firefox(options=options)
        driver.set_window_size(1440, 900)
    else:
        options = webdriver.ChromeOptions()
        if config.headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1440,900")
        options.add_argument("--lang=vi-VN")
        # Không hiện hộp thoại lưu mật khẩu / cảnh báo mật khẩu bị lộ che mất giao diện
        options.add_experimental_option("prefs", {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        })
        driver = webdriver.Chrome(options=options)  # Selenium Manager tự tải chromedriver
    driver.implicitly_wait(0)
    return driver


@pytest.fixture
def driver(config, request):
    driver = _make_driver(config)
    yield driver
    # Chụp màn hình khi test lỗi để xem lại
    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        REPORTS.mkdir(exist_ok=True)
        driver.save_screenshot(str(REPORTS / f"{request.node.name}.png"))
    driver.quit()


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, f"rep_{rep.when}", rep)


@pytest.fixture
def admin(driver, config) -> AdminLayout:
    """Trình duyệt đã đăng nhập quản trị (đang ở trang Thống kê)."""
    AdminLoginPage(driver, config).load().login(config.admin_email, config.admin_password).wait_logged_in()
    return AdminLayout(driver, config)


@pytest.fixture
def customer(driver, config) -> CustomerLoginPage:
    """Trình duyệt đã đăng nhập bằng tài khoản khách hàng có sẵn."""
    page = CustomerLoginPage(driver, config).load()
    page.login(config.customer_email, config.customer_password).wait_logged_in()
    return page
