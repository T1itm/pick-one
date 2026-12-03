"""Dice duel web page: enter players, roll, and see every round."""

from flask import Blueprint, render_template, request

from pick_one.dice import duel, parse_players, validate_players

bp = Blueprint("dice", __name__)


@bp.route("/dice", methods=["GET", "POST"])
def page():
    if request.method == "GET":
        return render_template("dice.html")

    players_text = request.form.get("players", "")
    players = parse_players(players_text)
    error = validate_players(players)
    if error is not None:
        return render_template("dice.html", players_text=players_text, error=error)

    winner, rounds = duel(players)
    return render_template(
        "dice.html", players_text=players_text, winner=winner, rounds=rounds
    )
