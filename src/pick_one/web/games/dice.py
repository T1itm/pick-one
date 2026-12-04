"""Dice duel web page: two dice each, the lowest sum is picked."""

from flask import Blueprint, jsonify, render_template, request

from pick_one.dice import duel_lowest_sum, parse_players, validate_players

bp = Blueprint("dice", __name__)


@bp.route("/dice", methods=["GET", "POST"])
def page():
    """Normal page. The POST branch is the fallback when JavaScript is off."""
    if request.method == "GET":
        return render_template("dice.html")

    players_text = request.form.get("players", "")
    players = parse_players(players_text)
    error = validate_players(players)
    if error is not None:
        return render_template("dice.html", players_text=players_text, error=error)

    loser, rounds = duel_lowest_sum(players)
    context = {"players_text": players_text, "loser": loser, "rounds": rounds}
    return render_template("dice.html", **context)


def describe_round(rolls):
    """Turn {name: (die1, die2)} into JSON-friendly dicts."""
    items = rolls.items()
    return [{"name": n, "dice": list(d), "total": sum(d)} for n, d in items]


@bp.route("/dice/roll", methods=["POST"])
def roll_api():
    """JSON API used by dice.js to animate the result."""
    players = parse_players(request.form.get("players", ""))
    error = validate_players(players)
    if error is not None:
        return jsonify(error=error), 400

    loser, rounds = duel_lowest_sum(players)
    return jsonify(loser=loser, rounds=[describe_round(r) for r in rounds])
