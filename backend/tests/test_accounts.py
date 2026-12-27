def test_create_account_starts_with_zero_balance(client):
    response = client.post("/accounts",json={"name":"Rayyan"})

    assert response.status_code == 201
    assert response.json()["balance"] == 0

def test_error_account_name_with_only_spaces(client):
    response = client.post("/accounts",json={"name":"  "})

    assert response.status_code == 422

def test_unknown_account_returns_404(client):
    account_id = "00000000-0000-0000-0000-000000000000"
    response = client.get(f"/accounts/{account_id}")
    assert response.status_code == 404