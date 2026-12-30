import uuid
from concurrent.futures import ThreadPoolExecutor


def test_transfer_moves_money(client):
    alice = client.post("/accounts",json={"name":"Alice"}).json()["id"]
    bob = client.post("/accounts",json={"name":"Bob"}).json()["id"]

    response = client.post("/transactions",json={"id":str(uuid.uuid4()),"payer_account_id" : alice,"payee_account_id": bob,"amount" : 3000})
    
    assert response.status_code == 201
    assert response.json()["status"] == "CONFIRMED"

    alice_now = client.get(f"/accounts/{alice}").json()

    assert alice_now["balance"] == 97_000

    bob_now = client.get(f"/accounts/{bob}").json()

    assert bob_now["balance"] == 103_000

def test_insufficient_funds_is_rejected(client):

    alice = client.post("/accounts",json={"name":"alice"}).json()["id"]

    bob = client.post("/accounts",json={"name":"bob"}).json()["id"]

    response = client.post("/transactions",json={"id":str(uuid.uuid4()),"payer_account_id" : alice,"payee_account_id": bob,"amount" : 500_000})

    assert response.status_code == 201
    assert response.json()["status"] == "REJECTED"

    alice_now = client.get(f"/accounts/{alice}").json()
    assert alice_now["balance"] == 100_000

    bob_now = client.get(f"/accounts/{bob}").json()
    assert bob_now["balance"] == 100_000

def test_two_payments_cannot_spend_the_same_money(client):

    alice = client.post("/accounts",json={"name":"Alice"}).json()["id"]
    bob = client.post("/accounts",json={"name":"Bob"}).json()["id"]

    def pay(_):
        reply = client.post("/transactions",json={"id":str(uuid.uuid4()),"payer_account_id":alice,"payee_account_id":bob,"amount":80_000}).json()
        return reply["status"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(pay, range(2)))

    assert sorted(results) == ["CONFIRMED","REJECTED"]
    
    
    alice_now= client.get(f"/accounts/{alice}").json()
    assert alice_now["balance"] == 20_000
    