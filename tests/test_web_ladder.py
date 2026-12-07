import html as html_lib
import json
import random
import re

import pytest

from pick_one.ladder import build_ladder, compute_outcomes
from pick_one.web.app import create_app


def make_client(seed=0):
    app = create_app()
    app.config["TESTING"] = True
    app.config["RNG"] = random.Random(seed)
    return app.test_client()


@pytest.fixture
def client():
    return make_client()


def post(client, names, results):
    return client.post("/ladder", data={"names": names, "results": results})


def test_ladder_page_shows_form(client):
    html = client.get("/ladder").get_data(as_text=True)
    assert '<form method="post">' in html
    assert 'name="names"' in html
    assert 'name="results"' in html
    assert 'class="ladder"' not in html


def test_ladder_shows_ladder_and_a_result_for_every_player(client):
    response = post(client, "Ann, Ben, Cho", "X, Y, Z")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'class="ladder"' in html
    for name in ["Ann", "Ben", "Cho"]:
        assert f"<li>{name} -&gt; " in html


def test_ladder_matches_the_same_ladder_as_the_game_logic():
    html = post(make_client(42), "Ann, Ben, Cho", "X, Y, Z").get_data(as_text=True)

    expected_ladder = build_ladder(3, rng=random.Random(42))
    outcomes = compute_outcomes(expected_ladder, 3)
    for name, end in zip(["Ann", "Ben", "Cho"], outcomes):
        assert f"<li>{name} -&gt; {['X', 'Y', 'Z'][end]}</li>" in html
    assert html.count('class="rung"') == sum(sum(row) for row in expected_ladder)
    assert html.count('class="rail"') == 3


def test_ladder_gives_every_player_a_different_result():
    for seed in range(20):
        html = post(make_client(seed), "A, B, C, D", "w, x, y, z").get_data(as_text=True)
        lines = [line for line in html.splitlines() if line.strip().startswith("<li>")]
        results = [line.split("-&gt; ")[1].replace("</li>", "") for line in lines]
        assert sorted(results) == ["w", "x", "y", "z"]


def test_ladder_is_repeatable_with_same_seed():
    first = post(make_client(7), "A, B, C", "x, y, z").get_data(as_text=True)
    second = post(make_client(7), "A, B, C", "x, y, z").get_data(as_text=True)
    assert first == second


@pytest.mark.parametrize(
    "names, results, message",
    [
        ("Only", "x", "Please enter 2-10 players."),
        ("A, A", "x, y", "Names must be different from each other."),
        ("A,,B", "x, y, z", "A name is empty."),
        ("A, B", "x, y, z", "Please enter exactly 2 results"),
        ("A, B", "x,", "A result is empty."),
        ("A, abcdefgh", "x, y", "is too long"),
        ("A, B", "x, abcdefgh", "is too long"),
        ("A, 철수영희", "x, y", "is too long"),
    ],
)
def test_ladder_shows_error_for_invalid_input(client, names, results, message):
    html = post(client, names, results).get_data(as_text=True)
    assert message in html
    assert 'class="ladder"' not in html
    assert "-&gt;" not in html


def test_ladder_shows_error_for_missing_fields(client):
    html = client.post("/ladder", data={}).get_data(as_text=True)
    assert "Please enter 2-10 players." in html
    assert 'class="ladder"' not in html


def test_ladder_keeps_input_after_submit(client):
    html = post(client, "Ann, Ben", "x, y").get_data(as_text=True)
    assert 'value="Ann, Ben"' in html
    assert 'value="x, y"' in html


def test_ladder_keeps_input_after_error(client):
    html = post(client, "Only", "x").get_data(as_text=True)
    assert 'value="Only"' in html
    assert 'value="x"' in html


def test_ladder_escapes_html_in_names_and_results(client):
    html = post(client, "<i>, B", "<b>, y").get_data(as_text=True)
    assert "<i>" not in html
    assert "<b>" not in html
    assert "&lt;i&gt;" in html
    assert "&lt;b&gt;" in html


def test_ladder_escapes_html_in_error_message(client):
    html = post(client, "A, <b>A</b>", "x, y").get_data(as_text=True)
    assert "<b>A</b>" not in html
    assert "&lt;b&gt;A&lt;/b&gt;" in html


def test_ladder_accepts_korean_names(client):
    html = post(client, "철수, 영희, Min", "꽝, 당첨, 꽝").get_data(as_text=True)
    assert 'class="ladder"' in html
    assert "<li>철수 -&gt; " in html


def read_paths(page):
    """Read the paths the page hands to ladder.js (data-paths='[...]')."""
    match = re.search(r"data-paths='([^']*)'", page)
    return json.loads(html_lib.unescape(match.group(1)))


def test_ladder_page_gives_every_player_a_path_that_matches_the_game_logic():
    page = post(make_client(11), "A, B, C, D", "w, x, y, z").get_data(as_text=True)
    ladder = build_ladder(4, rng=random.Random(11))
    outcomes = compute_outcomes(ladder, 4)

    paths = read_paths(page)
    assert len(paths) == 4
    for start, steps in enumerate(paths):
        assert len(steps) == len(ladder) + 1
        assert steps[0] == start
        assert steps[-1] == outcomes[start]


def test_ladder_paths_only_move_across_a_rung():
    seed = 5
    page = post(make_client(seed), "A, B, C, D, E", "v, w, x, y, z").get_data(as_text=True)
    ladder = build_ladder(5, rng=random.Random(seed))

    for steps in read_paths(page):
        for row, (before, after) in enumerate(zip(steps, steps[1:])):
            if before != after:
                assert abs(before - after) == 1
                assert ladder[row][min(before, after)]


def test_ladder_page_has_clickable_names_and_controls_and_script():
    page = post(make_client(), "Ann, Ben, Cho", "x, y, z").get_data(as_text=True)
    assert page.count('role="button"') == 3
    assert 'id="show-all"' in page
    assert 'id="reset-paths"' in page
    assert "ladder.js" in page
    # The results are still in the HTML for browsers without scripts.
    assert "<li>Ann -&gt; " in page


def test_ladder_script_is_served(client):
    response = client.get("/static/ladder.js")
    assert response.status_code == 200
    assert b"trace in pick_one.ladder" in response.data


@pytest.mark.parametrize("names, results", [("Only", "x"), ("", "")])
def test_ladder_page_without_a_ladder_has_no_paths_or_script(client, names, results):
    for page in (
        client.get("/ladder").get_data(as_text=True),
        post(client, names, results).get_data(as_text=True),
    ):
        assert "data-paths" not in page
        assert "ladder.js" not in page
