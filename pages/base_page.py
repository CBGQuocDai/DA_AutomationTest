"""Lớp cơ sở cho mọi Page Object: chờ, click, nhập liệu, tìm theo chữ hiển thị."""
import sys
import time

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.config import Config

SELECT_ALL = Keys.COMMAND if sys.platform == "darwin" else Keys.CONTROL


def xq(text: str) -> str:
    """Đưa một chuỗi bất kỳ (có thể chứa ' và ") vào XPath an toàn."""
    if "'" not in text:
        return f"'{text}'"
    if '"' not in text:
        return f'"{text}"'
    parts = text.split("'")
    return "concat(" + ", \"'\", ".join(f"'{p}'" for p in parts) + ")"


# ---- Các locator dựng theo chữ hiển thị trên giao diện ----

def button(text: str):
    return By.XPATH, f"//button[normalize-space()={xq(text)}]"


def button_contains(text: str):
    return By.XPATH, f"//button[contains(normalize-space(), {xq(text)})]"


def aria(label: str):
    return By.XPATH, f"//*[@aria-label={xq(label)}]"


def placeholder(text: str):
    return By.XPATH, f"//*[(self::input or self::textarea) and @placeholder={xq(text)}]"


def text_el(text: str):
    """Phần tử sâu nhất có chứa đoạn chữ (không tính phần tử cha bao ngoài)."""
    return By.XPATH, (f"//*[not(self::script)][contains(normalize-space(), {xq(text)})]"
                      f"[not(*[contains(normalize-space(), {xq(text)})])]")


def modal(title: str):
    """Popup (Modal/ConfirmDeleteModal) có tiêu đề h3 = title."""
    return By.XPATH, f"//h3[normalize-space()={xq(title)}]/ancestor::div[contains(@class,'inset-0')][1]"


APP_DIALOG = (By.XPATH, "//*[@role='dialog']")


class BasePage:
    def __init__(self, driver: WebDriver, config: Config):
        self.driver = driver
        self.config = config

    # ---- Điều hướng ----
    def open(self, path: str = "/"):
        self.driver.get(self.config.base_url + path)
        return self

    @property
    def path(self) -> str:
        url = self.driver.current_url
        return url[len(self.config.base_url):] if url.startswith(self.config.base_url) else url

    def wait_url_contains(self, fragment: str, timeout: int | None = None):
        self.wait(timeout).until(EC.url_contains(fragment))

    # ---- Chờ ----
    def wait(self, timeout: int | None = None) -> WebDriverWait:
        return WebDriverWait(self.driver, timeout or self.config.timeout,
                             ignored_exceptions=(StaleElementReferenceException,))

    def find(self, locator, timeout: int | None = None) -> WebElement:
        return self.wait(timeout).until(EC.presence_of_element_located(locator))

    def visible(self, locator, timeout: int | None = None) -> WebElement:
        return self.wait(timeout).until(EC.visibility_of_element_located(locator))

    def all_visible(self, locator) -> list[WebElement]:
        return [e for e in self.driver.find_elements(*locator) if e.is_displayed()]

    def is_visible(self, locator, timeout: float = 0) -> bool:
        try:
            if timeout:
                self.visible(locator, int(max(1, timeout)))
                return True
            return any(e.is_displayed() for e in self.driver.find_elements(*locator))
        except (TimeoutException, StaleElementReferenceException):
            return False

    def wait_gone(self, locator, timeout: int | None = None):
        self.wait(timeout).until(EC.invisibility_of_element_located(locator))

    def wait_text(self, text: str, timeout: int | None = None) -> WebElement:
        """Chờ tới khi đoạn chữ xuất hiện ở đâu đó trên trang."""
        return self.visible(text_el(text), timeout)

    def has_text(self, text: str) -> bool:
        return self.is_visible(text_el(text))

    def wait_no_text(self, text: str, timeout: int | None = None):
        self.wait(timeout).until(lambda d: not self.has_text(text))

    def body_text(self) -> str:
        return self.driver.find_element(By.TAG_NAME, "body").text

    # ---- Thao tác ----
    def click(self, locator_or_el, timeout: int | None = None):
        el = locator_or_el if isinstance(locator_or_el, WebElement) else \
            self.wait(timeout).until(EC.element_to_be_clickable(locator_or_el))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", el)
        try:
            el.click()
        except ElementClickInterceptedException:
            # Lớp phủ (toast, animation) đang che: bấm bằng JS
            self.driver.execute_script("arguments[0].click();", el)
        return el

    def click_button(self, text: str, within=None):
        if within is not None:
            el = self.wait().until(lambda d: next(
                (b for b in within.find_elements(By.XPATH, f".//button[normalize-space()={xq(text)}]")
                 if b.is_displayed() and b.is_enabled()), None))
            return self.click(el)
        return self.click(button(text))

    def fill(self, locator_or_el, value: str):
        """Nhập vào input React: xóa bằng phím (để React nhận onChange) rồi gõ giá trị mới."""
        el = locator_or_el if isinstance(locator_or_el, WebElement) else self.visible(locator_or_el)
        el.click()
        el.send_keys(SELECT_ALL, "a")
        el.send_keys(Keys.BACKSPACE)
        if value:
            el.send_keys(value)
        return el

    def upload(self, locator, file_path: str):
        """Chọn file cho input[type=file] (kể cả input bị ẩn bằng sr-only)."""
        self.find(locator).send_keys(file_path)

    # ---- Popup ----
    def modal(self, title: str, timeout: int | None = None) -> WebElement:
        return self.visible(modal(title), timeout)

    def wait_modal_closed(self, title: str, timeout: int | None = None):
        self.wait_gone(modal(title), timeout)

    def app_dialog(self, timeout: int | None = None) -> WebElement:
        """Hộp thoại thông báo/lỗi chung (AppDialog, có nút Đã hiểu)."""
        return self.visible(APP_DIALOG, timeout)

    def wait_toast(self, text: str, timeout: int | None = None) -> WebElement:
        return self.visible((By.XPATH, f"//*[@role='status' or @role='alert'][contains(normalize-space(), {xq(text)})]"),
                            timeout)

    @staticmethod
    def pause(seconds: float):
        """Dùng hạn chế: chỉ khi giao diện cố ý chờ (debounce ô tìm kiếm)."""
        time.sleep(seconds)
