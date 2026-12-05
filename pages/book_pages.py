"""Quản lý sách (Bảng 17-22) và trang chi tiết sách: chương, audio (Bảng 23-28)."""
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage, aria, button, placeholder, xq

SEARCH_DEBOUNCE = 0.8  # bảng sách tự lọc sau ~0,4 giây kể từ lần gõ cuối


class ManageBookPage(BasePage):
    PATH = "/admin/manage-book"
    SEARCH = placeholder("Tìm kiếm theo tên sách...")
    ROWS = (By.XPATH, "//tbody/tr[.//p[@title]]")

    def load(self):
        self.open(self.PATH)
        self.visible(self.SEARCH)
        self.wait_rows()
        return self

    def wait_rows(self):
        self.wait().until(lambda d: self.all_visible(self.ROWS) or self.has_text("Chưa có sách nào phù hợp"))
        return self

    def titles(self) -> list[str]:
        return [r.find_element(By.XPATH, ".//p[@title]").get_attribute("title") for r in self.all_visible(self.ROWS)]

    def row(self, title: str):
        return By.XPATH, f"//tbody/tr[.//p[@title={xq(title)}]]"

    def search(self, keyword: str):
        self.fill(self.SEARCH, keyword)
        self.pause(SEARCH_DEBOUNCE)
        self.wait().until(lambda d: all(keyword.lower() in t.lower() for t in self.titles())
                          or self.has_text("Chưa có sách nào phù hợp"))
        return self

    def choose_filter(self, current_label: str, option: str):
        """Ô lọc dạng Listbox: bấm ô đang hiện current_label rồi chọn option."""
        self.click((By.XPATH, f"//button[.//span[normalize-space()={xq(current_label)}]]"))
        self.click((By.XPATH, f"//*[@role='option'][normalize-space()={xq(option)}]"))
        self.pause(SEARCH_DEBOUNCE)
        self.wait_rows()
        return self

    def reset_filters(self):
        self.click(button("Đặt lại"))
        self.pause(SEARCH_DEBOUNCE)
        self.wait_rows()
        return self

    # ---- Menu thao tác của một dòng ----
    def open_actions(self, title: str):
        self.click((By.XPATH, f"//tbody/tr[.//p[@title={xq(title)}]][1]//button[@aria-label='Thao tác khác']"))
        self.visible((By.XPATH, "//*[@role='menuitem']"))
        return [e.text.strip() for e in self.all_visible((By.XPATH, "//*[@role='menuitem']"))]

    def choose_action(self, title: str, action: str):
        self.open_actions(title)
        self.click((By.XPATH, f"//*[@role='menuitem'][normalize-space()={xq(action)}]"))

    def status_of(self, title: str) -> str:
        return self.visible(self.row(title)).text

    def open_detail(self, title: str):
        self.click((By.XPATH, f"//tbody/tr//p[@title={xq(title)}]"))
        self.wait_url_contains("/admin/books/")
        return BookDetailAdminPage(self.driver, self.config).wait_loaded()

    # ---- Thêm / sửa sách ----
    COVER = (By.ID, "book-cover")
    PDF = (By.ID, "book-pdf")
    TITLE = (By.ID, "book-title")
    DESCRIPTION = (By.ID, "book-description")
    PRICE = (By.ID, "book-price")
    VOICE = (By.ID, "book-voice")

    def pick_many(self, field_placeholder: str, value: str):
        box = self.visible(placeholder(field_placeholder))
        self.fill(box, value)
        self.click((By.XPATH, f"//div[contains(@class,'cursor-pointer')][.//span[normalize-space()={xq(value)}]]"))
        box.send_keys(Keys.ESCAPE)

    def create(self, cover: str, pdf: str, title: str, description: str, price: str,
               voice: str | None = None, category: str | None = None, author: str | None = None):
        self.click(button("Thêm sách"))
        dialog = self.modal("Thêm sách mới")
        self.upload(self.COVER, cover)
        self.upload(self.PDF, pdf)
        self.fill(self.TITLE, title)
        self.fill(self.DESCRIPTION, description)
        self.fill(self.PRICE, price)
        select = Select(self.visible(self.VOICE))
        if voice:
            select.select_by_visible_text(voice)
        elif len(select.options) > 1:
            select.select_by_index(1)
        if category:
            self.pick_many("Tìm kiếm và chọn thể loại...", category)
        if author:
            self.pick_many("Tìm kiếm và chọn tác giả...", author)
        self.click_button("Tạo sách", within=dialog)
        return dialog

    def delete(self, title: str):
        self.choose_action(title, "Xóa sách")
        dialog = self.modal("Xóa sách")
        self.click_button("Xóa", within=dialog)
        self.wait_modal_closed("Xóa sách")


class BookDetailAdminPage(BasePage):
    CHAPTER_HEADER = (By.XPATH, "//h2[contains(normalize-space(), 'Danh sách chương (')]")
    CHAPTER_SEARCH = placeholder("Tìm theo tên hoặc số chương...")
    SAVE_STATE = (By.XPATH, "//*[normalize-space()='Đã lưu' or normalize-space()='Chưa lưu']")

    def wait_loaded(self):
        self.visible(self.CHAPTER_HEADER, 30)
        return self

    def chapter_count(self) -> int:
        text = self.visible(self.CHAPTER_HEADER).text
        return int(text.split("(")[1].split(")")[0])

    def chapter_item(self, title: str):
        return By.XPATH, (f"//div[contains(@class,'rounded-xl') and contains(@class,'cursor-pointer')]"
                          f"[.//*[normalize-space()={xq(title)}]]")

    def select_chapter(self, title: str):
        self.fill(self.CHAPTER_SEARCH, title)
        self.click(self.chapter_item(title))
        self.fill(self.CHAPTER_SEARCH, "")
        return self

    def add_chapter(self, title: str, order: str | None = None) -> str:
        """Thêm chương; trả về thứ tự mà popup điền sẵn (lớn nhất + 1)."""
        self.click(button("Thêm chương"))
        dialog = self.modal("Thêm chương mới")
        inputs = [i for i in dialog.find_elements(By.TAG_NAME, "input") if i.is_displayed()]
        suggested = inputs[1].get_attribute("value")
        self.fill(inputs[0], title)
        if order is not None:
            self.fill(inputs[1], order)
        self.click_button("Lưu chương", within=dialog)
        self.wait_modal_closed("Thêm chương mới")
        return suggested

    def rename_current_chapter(self, new_title: str):
        self.click(aria("Đổi tiêu đề hoặc thứ tự chương"))
        dialog = self.modal("Chỉnh sửa thông tin chương")
        title_input = [i for i in dialog.find_elements(By.TAG_NAME, "input") if i.is_displayed()][0]
        old = title_input.get_attribute("value")
        self.fill(title_input, new_title)
        self.click_button("Lưu thay đổi", within=dialog)
        self.wait_modal_closed("Chỉnh sửa thông tin chương")
        return old

    def delete_current_chapter(self):
        self.click(aria("Xóa chương này"))
        dialog = self.modal("Xóa chương")
        self.click_button("Xóa", within=dialog)
        self.wait_modal_closed("Xóa chương")

    # ---- Audio (Bảng 26, 27) ----
    AUDIO_BUTTON = aria("Âm thanh")
    CHAPTER_AUDIO = aria("Audio của chương")
    # Nút Upload audio tạo một input[type=file] không gắn vào trang rồi gọi .click() để mở hộp chọn file.
    # Selenium chỉ gửi file được vào input có trong DOM, nên chặn .click() và gắn input đó vào trang.
    _CAPTURE_FILE_INPUT = """
        if (!window.__atOrigInputClick) {
          window.__atOrigInputClick = HTMLInputElement.prototype.click;
          HTMLInputElement.prototype.click = function () {
            if (this.type === 'file') {
              this.id = '__at_file_input';
              this.style.display = 'none';
              document.body.appendChild(this);
              return;
            }
            return window.__atOrigInputClick.call(this);
          };
        }
    """

    def open_audio_panel(self):
        self.click(self.AUDIO_BUTTON)
        self.visible((By.XPATH, "//h3[normalize-space()='Tạo audio bằng AI']"))
        return self

    def upload_audio(self, file_path: str):
        """Bấm Upload audio trong bảng âm thanh và chọn file."""
        self.driver.execute_script(self._CAPTURE_FILE_INPUT)
        self.click(button("Upload audio"))
        self.upload((By.ID, "__at_file_input"), file_path)

    def generate_audio(self, speed_label: str = "Chuẩn"):
        self.click(button(speed_label))
        self.click(button("Tạo audio"))
