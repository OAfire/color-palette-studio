import sqlite3

import pytest

from palette_app import create_app

VALID_COLORS = ["#123456", "#ABCDEF", "#987654"]


def create_payload(**overrides):
    payload = {
        "name": "Evening walk",
        "colors": VALID_COLORS,
        "locked": [1],
    }
    payload.update(overrides)
    return payload


def test_home_page_loads(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Palette Lab" in response.data
    assert b'id="randomize"' in response.data


def test_create_palette_returns_fields_and_types(client):
    response = client.post("/api/palettes", json=create_payload())

    assert response.status_code == 201
    palette = response.get_json()
    assert type(palette["id"]) is int
    assert palette["name"] == "Evening walk"
    assert isinstance(palette["created_at"], str)
    assert [color["hex"] for color in palette["colors"]] == [
        color.upper() for color in VALID_COLORS
    ]
    assert [color["position"] for color in palette["colors"]] == [0, 1, 2]
    assert [color["locked"] for color in palette["colors"]] == [False, True, False]


def test_palette_is_persisted_after_app_restarts(client, app):
    created = client.post("/api/palettes", json=create_payload())
    palette_id = created.get_json()["id"]

    restarted_app = create_app(
        {
            "TESTING": True,
            "DATABASE": app.config["DATABASE"],
        }
    )
    with restarted_app.test_client() as restarted_client:
        response = restarted_client.get(f"/api/palettes/{palette_id}")

    assert response.status_code == 200
    assert response.get_json()["name"] == "Evening walk"


def test_new_database_gets_synthetic_demo_palettes_once(tmp_path):
    database = str(tmp_path / "demo.sqlite3")
    app = create_app({"DATABASE": database})

    with app.test_client() as client:
        first_response = client.get("/api/palettes")
    assert first_response.status_code == 200
    assert len(first_response.get_json()) == 4

    restarted_app = create_app({"DATABASE": database})
    with restarted_app.test_client() as client:
        second_response = client.get("/api/palettes")
    assert len(second_response.get_json()) == 4


def test_list_palettes_returns_saved_items(client):
    client.post("/api/palettes", json=create_payload())
    client.post(
        "/api/palettes",
        json=create_payload(name="Spring", colors=["#010203", "#040506", "#070809"]),
    )

    response = client.get("/api/palettes")

    assert response.status_code == 200
    assert [palette["name"] for palette in response.get_json()] == [
        "Spring",
        "Evening walk",
    ]


def test_unknown_palette_returns_404(client):
    response = client.get("/api/palettes/999")

    assert response.status_code == 404
    assert response.get_json() == {"error": "palette_not_found"}


def test_delete_palette_removes_palette_and_color_rows(client, app):
    palette_id = client.post(
        "/api/palettes", json=create_payload()
    ).get_json()["id"]

    response = client.delete(f"/api/palettes/{palette_id}")
    assert response.status_code == 204
    assert client.get(f"/api/palettes/{palette_id}").status_code == 404

    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute(
            "SELECT count(*) FROM palette_colors WHERE palette_id = ?",
            (palette_id,),
        ).fetchone()[0] == 0


@pytest.mark.parametrize(
    ("payload", "error"),
    [
        (None, "invalid_json"),
        ({"name": "", "colors": VALID_COLORS}, "invalid_name"),
        ({"name": "x" * 81, "colors": VALID_COLORS}, "invalid_name"),
        ({"name": "Valid", "colors": ["red", "#123456", "#ABCDEF"]}, "invalid_colors"),
        ({"name": "Valid", "colors": ["#123456", "#ABCDEF"]}, "invalid_colors"),
        (
            {"name": "Valid", "colors": VALID_COLORS, "locked": [True]},
            "invalid_locked_positions",
        ),
        (
            {"name": "Valid", "colors": VALID_COLORS, "locked": [3]},
            "invalid_locked_positions",
        ),
        (
            {"name": "Valid", "colors": VALID_COLORS, "locked": [0, 0]},
            "invalid_locked_positions",
        ),
    ],
)
def test_create_palette_rejects_invalid_input(client, payload, error):
    response = client.post("/api/palettes", json=payload)

    assert response.status_code in (400, 422)
    assert response.get_json() == {"error": error}


def test_randomize_preserves_locked_colors_and_returns_hex_values(client):
    locked_positions = [0, 2]
    response = client.post(
        "/api/randomize",
        json={"colors": VALID_COLORS, "locked": locked_positions},
    )

    assert response.status_code == 200
    result = response.get_json()["colors"]
    assert len(result) == len(VALID_COLORS)
    assert result[0] == VALID_COLORS[0]
    assert result[2] == VALID_COLORS[2]
    assert all(
        isinstance(color, str)
        and len(color) == 7
        and color.startswith("#")
        and all(character in "0123456789ABCDEF" for character in color[1:])
        for color in result
    )


@pytest.mark.parametrize(
    ("payload", "error"),
    [
        ({"colors": ["#123456"], "locked": []}, "invalid_colors"),
        (
            {"colors": VALID_COLORS, "locked": ["0"]},
            "invalid_locked_positions",
        ),
        (
            {"colors": VALID_COLORS, "locked": [8]},
            "invalid_locked_positions",
        ),
    ],
)
def test_randomize_rejects_invalid_input(client, payload, error):
    response = client.post("/api/randomize", json=payload)

    assert response.status_code == 422
    assert response.get_json() == {"error": error}
