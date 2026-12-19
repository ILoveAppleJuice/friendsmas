"""Web layer only: pages, the JSON API, sessions and status codes.
The actual logic lives in users.py, secretsanta.py and food.py."""
from functools import wraps
import mimetypes
import os
import secrets

from flask import Flask, render_template, redirect, request, jsonify, session

import db
import secretsanta
import food
import users

# Windows doesn't always know .webp, and would serve those photos as a generic download
mimetypes.add_type("image/webp", ".webp")

app = Flask(__name__)


def load_secret_key():
    """The key that signs login cookies. Whoever knows it can make a cookie
    that logs them in as anyone, so it's kept out of git: it comes from the
    FRIENDSMAS_SECRET_KEY environment variable, or else from the file
    .secret_key, which is made with a random key the first time.
    (Changing the key logs everyone out, which does no harm.)"""
    key = os.environ.get("FRIENDSMAS_SECRET_KEY")
    if key:
        return key
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".secret_key")
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(secrets.token_hex(32))
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

app.secret_key = load_secret_key()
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
    return render_template("signup.html",
                           questions=secretsanta.load_questions(),
                           drawn=secretsanta.has_drawn())

@app.route("/home")
def home():
    user = users.get_user_data(session.get("id"))
    if not user:
        return redirect("/")
    # people sitting out Secret Santa don't get the snow globe
    return render_template("home.html", santa=user["ss_participant"])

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
    if ss_participant and secretsanta.has_drawn():
        # they wouldn't be in the draw, so they'd never get a person
        return error("Secret Santa names have already been drawn, but you can still sign up for food!", 400)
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

@app.route("/api/logout", methods=["POST"])
def logout_api():
    session.clear()
    return jsonify(ok=True)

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
        "photos": users.get_photos(),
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


# ---------------------------------------------------------------
# Every /api/ route runs while holding db.lock, one at a time. The server
# answers several people at once, and without this two requests could change
# the same data together (e.g. two sign-ups, or a dish added mid-save).
# They're all quick, so nobody notices the wait. Pages, pictures and CSS
# don't need it and still load side by side.
# ---------------------------------------------------------------

def one_at_a_time(route):
    @wraps(route)
    def wrapper(*args, **kwargs):
        with db.lock:
            return route(*args, **kwargs)
    return wrapper

for rule in app.url_map.iter_rules():
    if rule.rule.startswith("/api/"):
        app.view_functions[rule.endpoint] = one_at_a_time(app.view_functions[rule.endpoint])


if __name__ == "__main__":
    # waitress is a real web server; app.run() is only meant for testing
    # (Flask says so itself). Set FRIENDSMAS_PORT to use another port.
    from waitress import serve
    port = int(os.environ.get("FRIENDSMAS_PORT", 80))
    print(f"Friendsmas is running on port {port}. Press Ctrl+C to stop.")
    serve(app, host="0.0.0.0", port=port, threads=8)