"""Dice duel web page. The Dice duel owner implements the game here."""

from flask import Blueprint, render_template

bp = Blueprint("dice", __name__)


@bp.get("/dice")
def page():
    return render_template("dice.html")
