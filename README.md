# Phishing-URL-Checker
Paste a link and see if it has common warning signs of phishing.
Built for people who aren't confident spotting scam links.

## How to run
1. Open a terminal in the project folder.
2. Install the requirements: `pip install -r requirements.txt`
3. Start the app: `python app.py`
4. Open http://127.0.0.1:5000 in your browser.

Do not open `index.html` with Live Server or by double-clicking it. The page is
served by Flask, which fills in the CSS/JS links and answers the scan requests.

Optional: get a free PhishTank application key for a higher request limit and set it
before starting the app (`PHISHTANK_APP_KEY`).

## Important
The checker never opens or visits the link you paste. It reads the link as text and
sends it to PhishTank to see if it has been reported as phishing. Only the website
name (not the full link) is saved in the local database.

## Project layout
- `app.py` - Flask server and the `/api/scan` route
- `detector.py` - rules that check the URL text
- `phishtank.py` - looks the URL up on PhishTank
- `db.py` - saves each scan to a local SQLite file (`scans.db`)
- `templates/index.html`, `static/style.css`, `static/script.js` - the web page
