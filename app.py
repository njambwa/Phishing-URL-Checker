#   Starts a small web server on my own computer (http://127.0.0.1:5000).
#   Route "/"         -> sends the web page (templates/index.html) to the browser.
#   Route "/api/scan" -> receives a link from the page and does 3 things:
#       1. Checks the link's text with my own rules (detector.py)
#       2. Asks PhishTank if the link is a known phishing site (phishtank.py)
#       3. Saves a small record of the scan in my database (db.py)
#   Then it sends the result back to the page as JSON.
from urllib.parse import urlparse

from flask import Flask, render_template, request, jsonify

from db import init_db, save_scan
from detector import analyse_url
from phishtank import check_phishtank

app = Flask(__name__, static_folder="public", static_url_path="")
init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/scan", methods=["POST"])
def scan_url():
    data = request.get_json(silent=True) or {}
    url = str(data.get("url", "")).strip()

    # 1. Check the URL's text with our own rules.
    result = analyse_url(url)
    if not result["valid"]:
        return jsonify(result)

    # 2. Ask PhishTank whether this exact URL has been reported.
    candidate = url if "://" in url else "https://" + url
    phishtank = check_phishtank(candidate)

    if phishtank["listed"]:
        result["findings"].append({
            "message": "PhishTank lists this exact URL as a verified phishing site.",
            "points": 100,
        })
        result["score"] = 100
        result["risk"] = "High"
        result["summary"] = "Reported phishing site: do not open this link."
    elif phishtank["checked"]:
        result["summary"] += " It is not on PhishTank's list of reported phishing sites."
    else:
        result["summary"] += " PhishTank could not be reached, so only the URL text was checked."

    # 3. Save a small record of the scan in our own database.
    save_scan(urlparse(candidate).hostname, result["score"], result["risk"], phishtank["listed"])

    return jsonify(result)


if __name__ == "__main__":
    # Debug mode is useful while developing locally. Do not use it in production.
    app.run(debug=True)
