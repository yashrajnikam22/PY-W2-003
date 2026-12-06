from app.api.app import create_app

def test_not_found_error():

    app = create_app()
    app.config["TESTING"] = True

    client = app.test_client()

    response = client.get("/api/does-not-exist")

    assert response.status_code == 404
    assert response.json["status"] == "error"
    assert response.json["error_code"] == 404

def test_method_not_allowed_error():

    app = create_app()
    app.config["TESTING"] = True

    client = app.test_client()
    response = client.post("/api/health")

    assert response.status_code == 405
    assert response.json["status"] == "error"
    assert response.json["error_code"] == 405

def test_unexpected_error_handler():

    app = create_app()
    app.config["TESTING"] = True

    @app.route("/test-error")
    def trigger_test_error():
        raise RuntimeError("Internal test exception")

    client = app.test_client()

    response = client.get("/test-error")

    assert response.status_code == 500
    assert response.json["status"] == "error"
    assert response.json["error_code"] == 500

    assert "Internal test exception" not in response.get_data(as_text=True)
