import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from endpoints.bet_endpoint import BetEndpoint
from endpoints.models.bet_models import Selection
from endpoints.models.matches_models import MatchResponse
from pages.bet_slip import BetSlipPage
from pages.main_page import MainPage
from pages.receipt_modal import ReceiptModalPage

STAKE = 5.0


@pytest.fixture(autouse=True, scope="class")
def setup_and_teardown(request, web_app, api_session):
    """Reset balance and fetch API ground-truth match data for receipt verification"""
    bet_endpoint = BetEndpoint(api_session)
    request.cls.main_page = MainPage(web_app)
    request.cls.bet_slip_page = BetSlipPage(web_app)
    request.cls.receipt_modal = ReceiptModalPage(web_app)
    request.cls.bet_endpoint = bet_endpoint
    request.cls.driver = web_app

    bet_endpoint.reset_balance()
    request.cls.match = bet_endpoint.get_matches()[0]

    web_app.refresh()

    yield

    bet_endpoint.reset_balance()


class TestSuccessReceipt:
    main_page: MainPage
    bet_slip_page: BetSlipPage
    receipt_modal: ReceiptModalPage
    bet_endpoint: BetEndpoint
    driver: WebDriver
    match: MatchResponse

    _receipt: dict | None = None

    def place_bet_and_read_receipt(self) -> dict:
        """Place one bet on the first match's HOME selection and cache the receipt contents for all assertions"""
        if TestSuccessReceipt._receipt is None:
            self.main_page.click_odds_button(self.match.id, Selection.HOME)
            self.bet_slip_page.input_bet_slip_stake(STAKE)
            self.bet_slip_page.get_place_bet_button().click()
            TestSuccessReceipt._receipt = {
                "bet_id": self.receipt_modal.get_bet_id(),
                "match": self.receipt_modal.get_match_name(),
                "stake": self.receipt_modal.get_stake(),
                "odds": self.receipt_modal.get_odds(),
                "payout": self.receipt_modal.get_payout(),
            }
        return TestSuccessReceipt._receipt

    @pytest.mark.tc("TC-09")
    def test_receipt_shows_bet_id_stake_and_odds(self):
        """TC-09: Success receipt shows a bet ID, the entered stake, and the authoritative odds for the chosen selection"""
        receipt = self.place_bet_and_read_receipt()
        assert receipt["bet_id"], "Receipt should display a non-empty bet ID"
        assert receipt["stake"] == pytest.approx(STAKE, abs=0.01), f"Receipt stake {receipt['stake']} does not match entered stake {STAKE}"
        assert receipt["odds"] == pytest.approx(self.match.odds.home, abs=0.001), (
            f"Receipt odds {receipt['odds']} do not match API odds {self.match.odds.home} for the HOME selection"
        )

    @pytest.mark.xfail(reason="Defect: receipt shows teams reversed — 'Away vs Home' instead of 'Home vs Away' as shown in the bet slip", strict=False)
    @pytest.mark.tc("TC-09")
    def test_receipt_match_name_matches_selection(self):
        """TC-09: Success receipt match name matches the match the bet was placed on (home team first, as in the bet slip)"""
        receipt = self.place_bet_and_read_receipt()
        expected = f"{self.match.homeTeam} vs {self.match.awayTeam}"
        assert receipt["match"] == expected, f"Receipt match name '{receipt['match']}' does not match expected '{expected}'"

    @pytest.mark.xfail(reason="Defect: receipt payout does not equal stake × odds — the API returns the correct payout but the modal shows less", strict=False)
    @pytest.mark.tc("TC-09")
    def test_receipt_payout_equals_stake_times_odds(self):
        """TC-09: Success receipt potential payout equals stake × odds"""
        receipt = self.place_bet_and_read_receipt()
        expected_payout = STAKE * self.match.odds.home
        assert receipt["payout"] == pytest.approx(expected_payout, abs=0.01), (
            f"Receipt payout {receipt['payout']} does not equal stake × odds = {STAKE} × {self.match.odds.home} = {expected_payout}"
        )
