"""Flask application factory for Pick-One."""

from flask import Flask, render_template

from pick_one.web.games.dice import bp as dice_bp
from pick_one.web.games.ladder import bp as ladder_bp
from pick_one.web.games.spinner import bp as spinner_bp

GAMES = [
    {"name": "Ladder", "endpoint": "ladder.page", "description": "Match each player to a result."},
    {"name": "Spinner", "endpoint": "spinner.page", "description": "Pick one item at random."},
    {"name": "Dice duel", "endpoint": "dice.page", "description": "Roll two dice; the lowest total is picked."},
]


def create_app():
    """Create the Flask app and register every game Blueprint."""
    app = Flask(__name__)
    app.register_blueprint(ladder_bp)
    app.register_blueprint(spinner_bp)
    app.register_blueprint(dice_bp)

    @app.get("/")
    def index():
        return render_template("index.html", games=GAMES)

    return app
