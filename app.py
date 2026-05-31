import os
from datetime import datetime

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from oauth2client.service_account import ServiceAccountCredentials
import gspread

load_dotenv()

app = Flask(__name__)

SPREADSHEET_NAME = os.getenv("SPREADSHEET_NAME", "HindiMagazineData")
CREDENTIALS_FILE = os.getenv("CREDENTIALS_FILE", "credentials.json")

scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def get_sheet():
    creds = ServiceAccountCredentials.from_json_keyfile_name(CREDENTIALS_FILE, scope)
    client = gspread.authorize(creds)
    try:
        spreadsheet = client.open(SPREADSHEET_NAME)
    except gspread.SpreadsheetNotFound:
        raise RuntimeError(
            f"Spreadsheet '{SPREADSHEET_NAME}' not found. "
            "Create it at sheets.google.com and share with the service account email."
        )
    try:
        return spreadsheet.sheet1
    except gspread.exceptions.WorksheetNotFound:
        return spreadsheet.add_worksheet(title="Sheet1", rows=1000, cols=10)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/submit", methods=["POST"])
def submit():
    data = request.json
    if not data:
        return jsonify({"status": "error", "message": "No data provided"}), 400

    title = data.get("title", "").strip()
    content = data.get("content", "").strip()
    author = data.get("author", "").strip()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not title or not content:
        return jsonify({"status": "error", "message": "Title and content are required"}), 400

    try:
        sheet = get_sheet()
        sheet.append_row([title, author, content, timestamp])
        return jsonify({"status": "success", "message": "Data saved successfully"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


@app.route("/api/entries", methods=["GET"])
def get_entries():
    try:
        sheet = get_sheet()
        records = sheet.get_all_records()
        return jsonify({"status": "success", "data": records})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
