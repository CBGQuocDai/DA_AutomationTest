"""Thống kê (Bảng 42, 43)."""
from selenium.webdriver.common.by import By

from pages.base_page import BasePage, button, xq


class StatisticsPage(BasePage):
    PATH = "/admin/statistics"
    LOADED_AT = (By.XPATH, "//*[starts-with(normalize-space(), 'Số liệu lúc')]")
    REVENUE_SUMMARY = (By.XPATH, "//*[contains(normalize-space(), 'tháng gần nhất, tính')]"
                                 "[not(*[contains(normalize-space(), 'tháng gần nhất, tính')])]")
    PERIODS = ["7 ngày", "30 ngày", "3 tháng", "12 tháng", "Từ trước đến nay"]

    def load(self):
        self.open(self.PATH)
        return self.wait_loaded()

    def wait_loaded(self):
        self.visible(self.LOADED_AT, 30)
        return self

    def tab(self, name: str):
        return By.XPATH, f"//*[@role='tab'][normalize-space()={xq(name)}]"

    def open_tab(self, name: str):
        self.click(self.tab(name))
        self.wait().until(lambda d: self.driver.find_element(*self.tab(name)).get_attribute("aria-selected") == "true")
        return self

    def choose(self, label: str):
        """Nút chọn khoảng thời gian (6 tháng / 12 tháng / 7 ngày / ...) có aria-pressed."""
        locator = (By.XPATH, f"//button[@aria-pressed][normalize-space()={xq(label)}]")
        self.click(locator)
        self.wait().until(lambda d: self.driver.find_element(*locator).get_attribute("aria-pressed") == "true")
        return self

    def refresh(self):
        self.click(button("Làm mới"))
        return self
