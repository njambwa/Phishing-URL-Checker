#   Sends the link to PhishTank and asks: "Is this a verified phishing site?"
#   Returns whether the check worked ("checked") and whether the link was found on the list ("listed").
#   If PhishTank is slow, down or rate-limited, it gives up after 5 seconds so the app still works using only my own rules.
import base64
import os

import requests

# PhishTank's lookup API. It needs the link sent to it, so the link leaves your
# computer for this one check. PhishTank asks for a descriptive User-Agent.
CHECK_URL = "https://checkurl.phishtank.com/checkurl/"
USER_AGENT = "phishtank/phishing-url-checker"


def check_phishtank(url: str) -> dict:
    """
    Ask PhishTank whether this exact URL is on its list of verified phishing sites.

    Returns {"checked": bool, "listed": bool}.
    "checked" is False if PhishTank could not be reached (timeout, rate limit, etc.),
    so the app can carry on using only its own rules.
    """
    data = {
        "url": base64.b64encode(url.encode("utf-8")).decode("ascii"),
        "format": "json",
    }

    # Optional: a free application key gives you a higher request limit.
    app_key = os.environ.get("PHISHTANK_APP_KEY")
    if app_key:
        data["app_key"] = app_key

    try:
        response = requests.post(
            CHECK_URL,
            data=data,
            headers={"User-Agent": USER_AGENT},
            timeout=5,
        )
        response.raise_for_status()
        results = response.json().get("results", {})
    except (requests.RequestException, ValueError):
        return {"checked": False, "listed": False}

    # A URL counts only if it is in the database AND still marked as a valid phish.
    in_database = bool(results.get("in_database"))
    is_valid = str(results.get("valid", "")).lower() in ("y", "yes", "true")
    return {"checked": True, "listed": in_database and is_valid}
