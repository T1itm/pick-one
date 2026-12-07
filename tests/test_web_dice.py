import pytest

from pick_one.web.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_get_shows_the_player_form(client):
    response = client.get("/dice")
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert '<form method="post"' in html
    assert 'name="players"' in html


def test_post_valid_players_shows_round_and_winner(client, monkeypatch):
    monkeypatch.setattr(
        "pick_one.web.games.dice.duel_lowest_sum",
        lambda players: ("Alice", [{"Alice": (1, 2), "Bob": (6, 5)}]),
    )
    response = client.post("/dice", data={"players": "Alice, Bob"})
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Round 1" in html
    assert "Picked:" in html
    assert "Alice" in html
    assert "Tie!" not in html


def test_post_shows_tie_and_every_round(client, monkeypatch):
    monkeypatch.setattr(
        "pick_one.web.games.dice.duel_lowest_sum",
        lambda players: (
            "Alice",
            [{"Alice": (2, 2), "Bob": (2, 2)}, {"Alice": (1, 2), "Bob": (5, 6)}],
        ),
    )
    response = client.post("/dice", data={"players": "Alice, Bob"})
    html = response.get_data(as_text=True)
    assert "Round 1" in html
    assert "Round 2" in html
    assert "Tie!" in html


def test_post_real_duel_always_has_a_winner(client):
    response = client.post("/dice", data={"players": "Alice\nBob\nChris"})
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "Picked:" in html


@pytest.mark.parametrize(
    "players, message",
    [
        ("Alice", "at least 2"),
        ("A, B, C, D, E, F, G, H, I", "at most 8"),
        ("Alice, Alice", "must be different"),
        ("", "at least 2"),
    ],
)
def test_post_invalid_players_shows_error(client, players, message):
    response = client.post("/dice", data={"players": players})
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert message in html
    assert "Picked:" not in html
    assert 'name="players"' in html


def test_post_escapes_player_names(client):
    response = client.post("/dice", data={"players": "<script>, Bob"})
    html = response.get_data(as_text=True)
    assert "&lt;script&gt;" in html
    assert "<script>" not in html
