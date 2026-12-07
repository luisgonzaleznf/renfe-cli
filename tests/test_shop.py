"""shop.link(): the page on Renfe's website where a search continues, to pick the train and pay."""

import webbrowser
from datetime import date

import pytest
from urllib.parse import parse_qs, urlsplit

from renfe import config, shop
from renfe.stations import parse

from fakes import STATIONS

EVERY = {s.code: s for s in parse(STATIONS)}
MADRI, BARCE, SANTS = EVERY["MADRI"], EVERY["BARCE"], EVERY["71801"]


def parts(url):
    split = urlsplit(url)
    return f"{split.scheme}://{split.netloc}{split.path}", {k: v[0] for k, v in parse_qs(split.query).items()}


def test_before_the_cutoff_the_legacy_shop_takes_the_whole_search():
    page = shop.link(MADRI, BARCE, date(2026, 11, 20))
    base, query = parts(page["url"])
    assert base == "https://venta.renfe.com/vol/buscarTren.do"
    assert query["cdgoOrigen"] == "0071,MADRI,null"
    assert query["cdgoDestino"] == "0071,BARCE,null"
    assert query["FechaIdaSel"] == "20/11/2026"
    assert query["adultos_"] == "1"
    assert page["prefilled"] == ["origin", "destination", "date", "one_way"]
    assert page["next"] == "Pick your train."


def test_from_the_cutoff_the_new_shop_takes_route_but_not_date():
    page = shop.link(SANTS, MADRI, config.NSV_FIRST_SALE_DATE)
    base, query = parts(page["url"])
    assert base == "https://venta.rsv.renfe.com/coext/search"
    assert query == {"originUicStationCode": "71801", "destinationUicStationCode": "MADRI", "isOneWay": "true"}
    assert "date" not in page["prefilled"]
    assert "2027-01-25" in page["next"]  # says which date to pick


def test_last_legacy_day_still_goes_to_the_legacy_shop():
    page = shop.link(MADRI, BARCE, date(2027, 1, 24))
    assert page["url"].startswith("https://venta.renfe.com/vol/buscarTren.do?")


def test_open_in_browser_reports_failure(monkeypatch):
    monkeypatch.setattr(webbrowser, "open", lambda url, new=0: False)
    assert shop.open_in_browser("https://example.com/") is False

    def broken(url, new=0):
        raise webbrowser.Error("no runnable browser")

    monkeypatch.setattr(webbrowser, "open", broken)
    assert shop.open_in_browser("https://example.com/") is False


def test_the_no_browser_guard_is_never_swallowed():
    """conftest's guard must fail any test that reaches the real webbrowser.open."""
    with pytest.raises(AssertionError, match="real browser"):
        shop.open_in_browser("https://example.com/")

