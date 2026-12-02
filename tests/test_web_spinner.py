import random

import pytest

from pick_one.web.app import create_app


def make_client(seed=0):
    app = create_app()
    app.config["TESTING"] = True
    app.config["RNG"] = random.Random(seed)
    return app.test_client()


@pytest.fixture
def client():
    return make_client()


def picked_item(html):
    return html.split('<p class="result">')[1].split("</p>")[0]


def test_spinner_page_shows_form(client):
    html = client.get("/spinner").get_data(as_text=True)
    assert '<form method="post">' in html
    assert 'name="items"' in html


def test_spinner_picks_one_of_the_items(client):
    response = client.post("/spinner", data={"items": "Dongjun, Seungho, Jiho"})
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert "The spinner picked:" in html
    assert picked_item(html) in ["Dongjun", "Seungho", "Jiho"]


def test_spinner_is_repeatable_with_same_seed():
    first = make_client(42).post("/spinner", data={"items": "A, B, C, D"})
    second = make_client(42).post("/spinner", data={"items": "A, B, C, D"})
    assert picked_item(first.get_data(as_text=True)) == picked_item(second.get_data(as_text=True))


def test_spinner_shows_error_for_too_few_items(client):
    html = client.post("/spinner", data={"items": "Only one"}).get_data(as_text=True)
    assert "Please enter at least 2 items." in html
    assert "The spinner picked:" not in html


def test_spinner_keeps_input_after_submit(client):
    html = client.post("/spinner", data={"items": "A, B"}).get_data(as_text=True)
    assert 'value="A, B"' in html


def test_spinner_escapes_html_in_items(client):
    html = client.post("/spinner", data={"items": "<b>A</b>, B"}).get_data(as_text=True)
    assert "<b>A</b>" not in html
    assert "&lt;b&gt;A&lt;/b&gt;" in html
  
