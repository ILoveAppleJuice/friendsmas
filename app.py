"""Web layer only: pages, the JSON API, sessions and status codes.
The actual logic lives in users.py, secretsanta.py and food.py."""
from functools import wraps

from flask import Flask, render_template, redirect, request, jsonify, session

import secretsanta
import food
import users

app = Flask(__name__)
app.secret_key = "sigmasigmaboy"
app.json.sort_keys = False  # keep food categories (and preferences) in their saved order


# ---------------------------------------------------------------
# Pages: each one is an empty shell; its script in static/js/
# fetches the data from the /api/ routes below.
# ---------------------------------------------------------------

@app.route("/")
def index():
    if users.get_user_data(session.get("id")):
        return redirect("/home")
    return render_template("index.html")

@app.route("/signup")
def signup():
    return render_template("signup.html", questions=secretsanta.load_questions())

@app.route("/home")
def home():
    return render_template("home.html")

@app.route("/people")
def people():
    return render_template("people.html")

@app.route("/food")
def food_page():
    return render_template("food.html")


# ---------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------

def login_required(route):
    """Replies 401 when nobody is logged in. The pages send you to the front page on a 401."""
    @wraps(route)
    def wrapper(*args, **kwargs):
        if not users.get_user_data(session.get("id")):
            session.pop("id", None)  # clear an id for a user that no longer exists
            return jsonify(error="Not logged in"), 401
        return route(*args, **kwargs)
    return wrapper

def body():
    """the request's JSON body, or {} if there isn't one"""
    return request.get_json(silent=True) or {}

def error(message, status):
    return jsonify(error=str(message)), status


# ---------------------------------------------------------------
# Accounts
# ---------------------------------------------------------------

@app.route("/api/login", methods=["POST"])
def login_api():
    id = users.get_id_from_name(str(body().get("name", "")))
    if not id:
        return error("We couldn't find that name. Did you sign up?", 404)

    session["id"] = id
    return jsonify(ok=True)

@app.route("/api/signup", methods=["POST"])
def signup_api():
    data = body()
    ss_participant = bool(data.get("ss_participant", False))
    try:
        # people sitting out Secret Santa don't get asked anything
        preferences = secretsanta.clean_answers(data.get("preferences", {})) if ss_participant else {}
        id = users.add_user(data.get("name"), ss_participant, preferences)
    except ValueError as e:
        return error(e, 400)

    if not id:
        return error("Someone already signed up with that name. Log in instead?", 409)

    session["id"] = id
    return jsonify(ok=True), 201

@app.route("/api/me", methods=["GET"])
@login_required
def me():
    id = session["id"]
    return jsonify({
        "id": id,
        "data": users.get_user_data(id),
    })

@app.route("/api/people", methods=["GET"])
@login_required
def people_api():
    return jsonify({
        "people": users.get_everyone(),
        "me": session["id"],
    })


# ---------------------------------------------------------------
# Secret Santa
# ---------------------------------------------------------------

@app.route("/api/assignment", methods=["GET"])
@login_required
def assignment():
    # None before the draw
    return jsonify(assignment=secretsanta.get_assigned_person(session["id"]))


# ---------------------------------------------------------------
# Food
# ---------------------------------------------------------------

@app.route("/api/food", methods=["GET"])
@login_required
def get_food():
    return jsonify({
        **food.get_food_data(),
        "names": users.get_names(),
        "me": session["id"],
    })

@app.route("/api/food/add", methods=["POST"])
@login_required
def add_food():
    data = body()
    try:
        # the person comes from the session, never from the request
        food.add_dish(session["id"], data.get("category"), data.get("title"), data.get("description"))
    except ValueError as e:
        return error(e, 400)
    return jsonify(ok=True), 201

@app.route("/api/food/remove", methods=["POST"])
@login_required
def remove_food():
    data = body()
    try:
        food.remove_dish(session["id"], data.get("category"), data.get("id"))
    except food.NotYourDish as e:
        return error(e, 403)
    except food.DishNotFound as e:
        return error(e, 404)
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0",port=67)
