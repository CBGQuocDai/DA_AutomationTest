"""Website khách hàng: danh sách sách, chi tiết sách, nghe, mua, yêu thích, đánh giá (Bảng 12-16)."""
from urllib.parse import quote

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from pages.base_page import BasePage, aria, button_contains, placeholder, xq


class BooksPage(BasePage):
    PATH = "/customer/books"
    SEARCH = placeholder("Tìm kiếm theo tên sách...")
    CARD_LINKS = (By.XPATH, "//main//a[contains(@href,'/customer/books/')][.//*[@title]]")

    def load(self):
        self.open(self.PATH)
        self.visible(self.SEARCH)
        return self

    def search(self, keyword: str):
        box = self.fill(self.SEARCH, keyword)
        box.send_keys(Keys.ENTER)
        self.wait_url_contains("search=")
        self.wait_results()
        return self

    def choose_category(self, name: str):
        self.click((By.XPATH, f"//*[@aria-label='Lọc theo danh mục']//button[normalize-space()={xq(name)}]"))
        self.wait().until(lambda d: self.driver.find_element(
            By.XPATH, f"//*[@aria-label='Lọc theo danh mục']//button[normalize-space()={xq(name)}]"
        ).get_attribute("aria-pressed") == "true")
        self.wait_results()
        return self

    def wait_results(self):
        self.pause(0.5)
        self.wait().until(lambda d: self.all_visible(self.CARD_LINKS) or self.has_text("Không tìm thấy sách phù hợp"))
        return self

    def titles(self) -> list[str]:
        result = []
        for link in self.all_visible(self.CARD_LINKS):
            title = link.find_element(By.XPATH, ".//*[@title]").get_attribute("title")
            if title not in result:
                result.append(title)
        return result

    def open_book(self, title: str) -> "BookDetailPage":
        self.click((By.XPATH, f"//main//a[contains(@href,'/customer/books/')][.//*[@title={xq(title)}]]"))
        return BookDetailPage(self.driver, self.config).wait_loaded()

    def open_book_by_search(self, title: str) -> "BookDetailPage":
        self.open(f"{self.PATH}?search={quote(title)}")
        self.wait_results()
        return self.open_book(title)


class BookDetailPage(BasePage):
    LISTEN = (By.XPATH, "//button[.//span[normalize-space()='Nghe thử miễn phí' or normalize-space()='Nghe ngay' "
                        "or normalize-space()='Nghe tiếp']]")
    BUY = button_contains("Mua sách •")
    OWNED = (By.XPATH, "//*[contains(normalize-space(), 'Đã sở hữu sách')]")
    FAVORITE_ADD = aria("Thêm vào yêu thích")
    FAVORITE_REMOVE = aria("Bỏ yêu thích")
    PLAYER = aria("Trình phát âm thanh")
    QR = (By.XPATH, "//img[@alt='Mã QR thanh toán VietQR']")
    REVIEW_TEXT = placeholder("Bạn cảm nhận thế nào về cuốn sách này?")

    def wait_loaded(self):
        self.wait_url_contains("/customer/books/")
        self.wait().until(lambda d: self.is_visible(self.LISTEN) or self.is_visible(self.BUY))
        return self

    def is_owned(self) -> bool:
        return self.is_visible(self.OWNED, timeout=3)

    def listen(self):
        self.click(self.LISTEN)
        return self.visible(self.PLAYER, 30)

    def buy(self):
        self.click(self.BUY)
        return self.visible(self.QR, 30)

    def toggle_favorite(self) -> bool:
        """Bấm biểu tượng yêu thích; trả về trạng thái mới (True = đã yêu thích)."""
        was_favorite = self.is_visible(self.FAVORITE_REMOVE)
        self.click(self.FAVORITE_REMOVE if was_favorite else self.FAVORITE_ADD)
        self.visible(self.FAVORITE_ADD if was_favorite else self.FAVORITE_REMOVE)
        return not was_favorite

    def is_favorite(self) -> bool:
        self.wait().until(lambda d: self.is_visible(self.FAVORITE_ADD) or self.is_visible(self.FAVORITE_REMOVE))
        return self.is_visible(self.FAVORITE_REMOVE)


class ProfilePage(BasePage):
    PATH = "/customer/profile"

    def load(self):
        self.open(self.PATH)
        return self

    def open_tab(self, label: str):
        self.click((By.XPATH, f"//*[self::button or self::a][normalize-space()={xq(label)}]"))
        return self

    def favorite_titles(self) -> list[str]:
        self.wait().until(lambda d: self.all_visible((By.XPATH, "//*[starts-with(@aria-label,'Bỏ yêu thích ')]"))
                          or self.has_text("Chưa có"))
        return [e.get_attribute("aria-label")[len("Bỏ yêu thích "):]
                for e in self.all_visible((By.XPATH, "//*[starts-with(@aria-label,'Bỏ yêu thích ')]"))]
