"""Spinner web page: enter items, then pick one at random."""

import random

from flask import Blueprint, current_app, render_template, request

from pick_one.spinner import MAX_ITEMS, MIN_ITEMS, parse_items, spin, validate_items

bp = Blueprint("spinner", __name__)


@bp.route("/spinner", methods=["GET", "POST"])
def page():
    """Show the form. On submit, check the items and spin once."""
    text = ""
    items = []
    result = None
    result_index = None
    error = None

    if request.method == "POST":
        text = request.form.get("items", "")
        items = parse_items(text)
        error = validate_items(items)
        if error is None:
            rng = current_app.config.get("RNG", random)
            result = spin(items, rng)
            result_index = items.index(result)

    return render_template(
        "spinner.html",
        text=text,
        items=items,
        result=result,
        result_index=result_index,
        error=error,
        min_items=MIN_ITEMS,
        max_items=MAX_ITEMS,
    )
