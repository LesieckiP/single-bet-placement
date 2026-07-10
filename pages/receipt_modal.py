import re

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ReceiptModalPage(BasePage):
    MODAL = (By.ID, "modal-success")
    TITLE = (By.CSS_SELECTOR, "#modal-success .modalTitle")
    BET_ID = (By.ID, "modal-success-bet-id")
    MATCH = (By.ID, "modal-success-match")
    STAKE = (By.ID, "modal-success-stake")
    ODDS = (By.ID, "modal-success-odds")
    PAYOUT = (By.ID, "modal-success-payout")
    CLOSE_BUTTON = (By.ID, "modal-success-close")
    CLOSE_X_BUTTON = (By.ID, "modal-success-close-x")

    def is_displayed(self) -> bool:
        return self.is_visible(self.MODAL)

    def get_title(self) -> str:
        return self.find_element(self.TITLE).text

    def get_bet_id(self) -> str:
        return self.find_element(self.BET_ID).text

    def get_match_name(self) -> str:
        return self.find_element(self.MATCH).text

    def get_stake(self) -> float:
        return self.__parse_money(self.find_element(self.STAKE).text)

    def get_odds(self) -> float:
        return float(self.find_element(self.ODDS).text)

    def get_payout(self) -> float:
        return self.__parse_money(self.find_element(self.PAYOUT).text)

    def close(self):
        self.click(self.CLOSE_BUTTON).click()

    @staticmethod
    def __parse_money(text: str) -> float:
        return float(re.sub(r"[^\d.]", "", text))
