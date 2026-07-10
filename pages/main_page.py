import re

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class MainPage(BasePage):
    BALANCE_ELEMENT = (By.ID, "header-balance")
    FIRST_POSSIBLE_ODDS_BUTTON = (By.CSS_SELECTOR, "#match-list div button")

    def get_title(self):
        return self.driver.title
    
    def get_balance(self):
        balance_str = self.find_element(self.BALANCE_ELEMENT).text
        return float(re.sub(r"[^\d.]", "", balance_str))
    
    def click_first_possible_odds_button(self):
        return self.find_element(self.FIRST_POSSIBLE_ODDS_BUTTON).click()

    def click_odds_button(self, match_id: str, selection: str):
        return self.click((By.ID, f"odds-{match_id}-{selection.lower()}")).click()

    def get_odds_button_value(self, match_id: str, selection: str) -> float:
        return float(self.find_element((By.CSS_SELECTOR, f"#odds-{match_id}-{selection.lower()} .oddsButtonValue")).text)