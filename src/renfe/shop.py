"""Links that continue a search on Renfe's website, where you pick the train and pay.

The open command builds the link and, when asked, opens it in your browser. A link can't
select a train: before the cut-off it opens the legacy shop's list of that day's trains, from it
the new shop's search page, and you choose the train there.
"""

import webbrowser
from datetime import date
from urllib.parse import urlencode

from . import config, legacy
from .stations import Station


def link(origin: Station, destination: Station, day: date) -> dict:
    """The page to open for this search, what it arrives with filled in, and what's left to do there."""
    if day < config.NSV_FIRST_SALE_DATE:  # sold on the legacy shop
        # its search takes the www.renfe.com form as a GET too, and redirects to that day's trains
        return {
            "url": f"{legacy.BASE}/buscarTren.do?{urlencode(legacy.search_form(origin, destination, day))}",
            "prefilled": ["origin", "destination", "date", "one_way"],
            "next": "Pick your train.",
        }
    query = {"originUicStationCode": origin.code, "destinationUicStationCode": destination.code, "isOneWay": "true"}
    return {
        "url": f"{config.SHOP_SEARCH_URL}?{urlencode(query)}",
        "prefilled": ["origin", "destination", "one_way"],
        "next": f"Pick {day.isoformat()} as the date (Renfe's new shop doesn't take one in a link), "
                "press 'Buscar billetes' and pick your train.",
    }


def open_in_browser(url: str) -> bool:
    """Open `url` in the default browser; False when there is none or it fails to start."""
    try:
        return bool(webbrowser.open(url, new=2))
    except (webbrowser.Error, OSError):
        return False
