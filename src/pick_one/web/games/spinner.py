"""Spinner web page. The Spinner owner implements the game here."""

from flask import Blueprint, render_template

bp = Blueprint("spinner", __name__)


@bp.get("/spinner")
def page():
    return render_template("spinner.html")
