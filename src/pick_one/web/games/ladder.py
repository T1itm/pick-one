"""Ladder web page: enter names and results, then see who gets which result."""

from flask import Blueprint, current_app, render_template, request

from pick_one.ladder import (
    MAX_LABEL_WIDTH,
    MAX_PLAYERS,
    MIN_PLAYERS,
    build_ladder,
    compute_outcomes,
    parse_items,
    trace,
    validate_names,
    validate_results,
)

bp = Blueprint("ladder", __name__)


@bp.route("/ladder", methods=["GET", "POST"])
def page():
    """Show the form. On submit, check the input and draw one ladder."""
    names_text = ""
    results_text = ""
    names = []
    results = []
    ladder = None
    matched = []
    paths = []
    error = None

    if request.method == "POST":
        names_text = request.form.get("names", "")
        results_text = request.form.get("results", "")
        names = parse_items(names_text)
        results = parse_items(results_text)

        # The checks in pick_one.ladder raise ValueError instead of returning a message.
        try:
            validate_names(names)
            validate_results(results, len(names))
        except ValueError as exc:
            error = str(exc)
        else:
            ladder = build_ladder(len(names), rng=current_app.config.get("RNG"))
            outcomes = compute_outcomes(ladder, len(names))
            matched = [(name, results[end]) for name, end in zip(names, outcomes)]
            # paths[i][k] is the line player i is on after the first k rows, so the page
            # can animate the walk. It reuses trace(), so the rules stay in one place.
            paths = [
                [trace(ladder[:rows], start) for rows in range(len(ladder) + 1)]
                for start in range(len(names))
            ]

    return render_template(
        "ladder.html",
        names_text=names_text,
        results_text=results_text,
        names=names,
        results=results,
        ladder=ladder,
        matched=matched,
        paths=paths,
        error=error,
        min_players=MIN_PLAYERS,
        max_players=MAX_PLAYERS,
        max_label_width=MAX_LABEL_WIDTH,
    )
