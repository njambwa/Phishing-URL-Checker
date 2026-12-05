from flask import Flask, render_template, request, jsonify
from detector import analyse_url

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/scan", methods=["POST"])
def scan_url():
    data = request.get_json(silent=True) or {}
    url = str(data.get("url", "")).strip()

    result = analyse_url(url)
    return jsonify(result)

if __name__ == "__main__":
    # Debug mode is useful while developing locally. Do not use it in production.
    app.run(debug=True)
