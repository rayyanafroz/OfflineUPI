import uuid


def test_retry_does_not_charge_twice(client):

    alice = client.post("/accounts",json={"name":"Alice"}).json()["id"]

    bob = client.post("/accounts",json={"name":"Bob"}).json()["id"]

    payment = {"id":str(uuid.uuid4()),"payer_account_id":alice,"payee_account_id":bob,"amount":3000}

    response = client.post("/transactions",json=payment)
    responst_2 = client.post("/transactions",json=payment)

    assert response.json()["id"] == responst_2.json()["id"]

    alice_now = client.get(f"/accounts/{alice}").json()

    assert alice_now["balance"] == 97_000

    bob_now = client.get(f"/accounts/{bob}").json()

    assert bob_now["balance"] == 103_000 