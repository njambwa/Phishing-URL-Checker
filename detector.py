
from urllib.parse import urlparse
import ipaddress
import re

SUSPICIOUS_WORDS = [
    "login", "verify", "account", "secure", "update",
    "password", "banking", "confirm", "wallet"
]

def analyse_url(raw_url: str) -> dict:
    """
    Check a URL's visible characteristics only.
    This function does NOT visit the website or prove that it is safe.
    """
    url = raw_url.strip()

    if not url:
        return {
            "valid": False,
            "error": "Please enter a URL to scan."
        }

    # Accept URLs with or without an explicit scheme.
    candidate = url if "://" in url else "https://" + url
    parsed = urlparse(candidate)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return {
            "valid": False,
            "error": "Please enter a valid URL, such as https://example.com."
        }

    hostname = parsed.hostname.lower()
    findings = []
    score = 0

    def add_finding(message: str, points: int):
        nonlocal score
        findings.append({"message": message, "points": points})
        score += points

    if parsed.scheme == "http":
        add_finding("The URL uses HTTP rather than HTTPS.", 15)

    if "@" in parsed.netloc:
        add_finding("The URL contains an @ symbol, which can be used to disguise the destination.", 20)

    try:
        ipaddress.ip_address(hostname)
        add_finding("The website uses an IP address instead of a normal domain name.", 20)
    except ValueError:
        pass

    if "xn--" in hostname:
        add_finding("The domain contains punycode, which can sometimes be used to imitate other domains.", 20)

    if len(url) > 100:
        add_finding("The URL is unusually long.", 10)

    if hostname.count(".") >= 4:
        add_finding("The domain has many subdomain levels.", 10)

    found_words = [word for word in SUSPICIOUS_WORDS if word in url.lower()]
    if found_words:
        add_finding(
            "The URL contains potentially misleading words: " + ", ".join(found_words) + ".",
            min(20, 5 * len(found_words))
        )

    score = min(score, 100)

    if score >= 50:
        risk = "High"
    elif score >= 20:
        risk = "Medium"
    else:
        risk = "Low"

    if findings:
        summary = "Potentially suspicious — warning signs were detected."
    else:
        summary = "No obvious warning signs detected. This does not guarantee the URL is safe."

    return {
        "valid": True,
        "url": url,
        "score": score,
        "risk": risk,
        "summary": summary,
        "findings": findings
    }
