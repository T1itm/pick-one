"""Ladder web page. The Ladder owner implements the game here."""

from flask import Blueprint, render_template

bp = Blueprint("ladder", __name__)


@bp.get("/ladder")
def page():
    return render_template("ladder.html")
