import pytest

from pick_one.web.app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_index_links_to_every_game(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    for path in ["/ladder", "/spinner", "/dice"]:
        assert f'href="{path}"' in html


@pytest.mark.parametrize("path", ["/ladder", "/spinner", "/dice"])
def test_game_pages_load(client, path):
    assert client.get(path).status_code == 200


def test_unknown_page_returns_404(client):
    assert client.get("/no-such-page").status_code == 404
