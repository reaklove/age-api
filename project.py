import calendar
import re
from datetime import date

from flask import Flask, jsonify, request

app = Flask(__name__)


def add_months(start, months):
    """Move a date forward by some months."""
    years, month_index = divmod(start.month - 1 + months, 12)
    year = start.year + years
    month = month_index + 1
    # Jan 31 + 1 month becomes the last day of February
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(start.day, last_day))


def calculate_age(birthday, today):
    months = (today.year - birthday.year) * 12 + today.month - birthday.month
    if add_months(birthday, months) > today:
        months -= 1
    days = (today - add_months(birthday, months)).days
    return {"years": months // 12, "months": months % 12, "days": days}


@app.get("/age")
def age():
    text = request.args.get("birthday")
    if not text:
        return jsonify(error="birthday is required"), 400

    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return jsonify(error="use the format YYYY-MM-DD"), 400

    try:
        birthday = date.fromisoformat(text)
    except ValueError:
        return jsonify(error="this date does not exist"), 400

    today = date.today()
    if birthday > today:
        return jsonify(error="birthday cannot be in the future"), 400

    return jsonify(calculate_age(birthday, today))


if __name__ == "__main__":
    app.run(debug=True)
