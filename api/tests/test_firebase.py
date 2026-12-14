from unittest.mock import patch

from flask import Flask, request

import main


def call(path, method="GET"):
    with Flask(__name__).test_request_context(path, method=method):
        return main.portalapi(request)


def test_health_route():
    response = call("/api/health")
    assert response.status_code == 200
    assert response.get_json()["success"]


def test_public_events_route():
    with patch("function_app.content_rows", return_value=[{"title": "Meetup"}]):
        response = call("/api/events")
    assert response.status_code == 200
    assert response.get_json()["data"] == [{"title": "Meetup"}]


def test_unknown_route_and_wrong_method():
    assert call("/api/missing").status_code == 404
    assert call("/api/health", "POST").status_code == 405
