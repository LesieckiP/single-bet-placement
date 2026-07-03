import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from endpoints.bet_endpoint import BetEndpoint
from endpoints.models.matches_models import MatchResponse
from pages.bet_slip import BetSlipPage
from pages.main_page import MainPage


@pytest.fixture(autouse=True, scope="class")
def setup_and_teardown(request, web_app, api_session):
    """Reset balance and fetch API ground-truth match data for payout verification"""
    bet_endpoint = BetEndpoint(api_session)
    request.cls.main_page = MainPage(web_app)
    request.cls.bet_slip_page = BetSlipPage(web_app)
    request.cls.bet_endpoint = bet_endpoint
    request.cls.driver = web_app

    bet_endpoint.reset_balance()
    request.cls.initial_balance = bet_endpoint.get_balance().balance
    request.cls.matches = bet_endpoint.get_matches()

    web_app.refresh()

    yield

    bet_endpoint.reset_balance()


class TestPotentialPayout:
    main_page: MainPage
    bet_slip_page: BetSlipPage
    bet_endpoint: BetEndpoint
    driver: WebDriver
    initial_balance: float
    matches: list[MatchResponse]

    @pytest.mark.tc("TC-10")
    def test_bet_slip_displays_correct_potential_payout(self):
        """TC-10: Bet slip displays correct potential payout (stake x odds) before placement"""
        assert self.main_page.get_title() == "Sports Betting QA", "Page not loaded correctly"

        match = self.matches[0]
        decimal_stake = 7.53
        round_stake = 25

        self.main_page.click_odds_button(match.id, "HOME")
        self.bet_slip_page.input_bet_slip_stake(decimal_stake)
        displayed_payout = self.bet_slip_page.get_potential_payout()
        expected_payout = round(decimal_stake * match.odds.home, 2)
        assert displayed_payout == pytest.approx(expected_payout, abs=0.01), (
            f"Payout for HOME selection is wrong: expected {expected_payout} ({decimal_stake} x {match.odds.home}), but bet slip shows {displayed_payout}"
        )

        self.bet_slip_page.input_bet_slip_stake(round_stake)
        displayed_payout = self.bet_slip_page.get_potential_payout()
        expected_payout = round(round_stake * match.odds.home, 2)
        assert displayed_payout == pytest.approx(expected_payout, abs=0.01), (
            f"Payout did not update with the stake: expected {expected_payout} ({round_stake} x {match.odds.home}), but bet slip shows {displayed_payout}"
        )

        self.main_page.click_odds_button(match.id, "DRAW")
        self.bet_slip_page.input_bet_slip_stake(round_stake)
        displayed_payout = self.bet_slip_page.get_potential_payout()
        expected_payout = round(round_stake * match.odds.draw, 2)
        assert displayed_payout == pytest.approx(expected_payout, abs=0.01), (
            f"Payout did not update with the odds: expected {expected_payout} ({round_stake} x {match.odds.draw}), but bet slip shows {displayed_payout}"
        )
