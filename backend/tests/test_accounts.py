def test_new_account_gets_welcome_bonus(client):
    response = client.post("/accounts",json={"name":"Rayyan"})

    assert response.status_code == 201
    assert response.json()["balance"] == 100_000

def test_error_account_name_with_only_spaces(client):
    response = client.post("/accounts",json={"name":"  "})

    assert response.status_code == 422

def test_unknown_account_returns_404(client):
    account_id = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/accounts/{account_id}")
    assert response.status_code == 404