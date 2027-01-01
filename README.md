# OfflineUPI

A payment app where people send money to each other, built to answer one question: what happens to a payment when the network is bad or missing?

This is a learning project. I'm building it by hand, one piece at a time, because I want to understand how payment systems work and not just use one. No real money is involved, and it is not connected to UPI, NPCI or any bank.

## What works today

The backend (the "bank") is working. Login comes next, then offline payments.

- Create an account. Each new INR account gets a ₹1,000 welcome balance to play with.
- Send money from one account to another.
- Look up a payment to see what happened to it.

## The parts I care about most

Moving a number from one row to another is easy. Doing it safely is the real work.

**Sending twice charges once.** If the reply gets lost, the app sends the same payment again with the same ID. The server sees it has already handled that ID and returns the first answer. This matters a lot once phones go offline.

**Two payments can't spend the same money.** Both accounts are locked while a payment runs. They are always locked in the same order, so two people paying each other at once don't get stuck waiting on each other.

**Every rupee is written down.** A successful payment adds a debit and a credit to a ledger, saved in the same database commit as the balances.

**Money isn't created out of nowhere.** The welcome balance is a normal transfer from a system account. That account is allowed to go negative, so all balances added together are always zero.

**A payment has clear steps.** It goes `CREATED` → `RECEIVED` → `PROCESSING` → `CONFIRMED` or `REJECTED`. The code refuses any jump that isn't allowed. Rejected payments are saved too, so a retry gets the same answer.

Amounts are stored as whole paise, never as decimals.

## Built with

Python, FastAPI, PostgreSQL (in Docker), SQLAlchemy, Alembic and pytest.

## How to run it

You need Docker, Python 3.12 or newer, and [uv](https://docs.astral.sh/uv/).

1. Create a file named `.env` in the project folder. Pick your own password.

   ```
   POSTGRES_USER=upi
   POSTGRES_PASSWORD=change-me
   POSTGRES_DB=offline_payment
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5434
   DATABASE_URL=postgresql+psycopg://upi:change-me@localhost:5434/offline_payment
   ```

2. Install, start the database and create the tables.

   ```bash
   uv sync
   docker compose up -d --wait
   uv run alembic upgrade head
   ```

3. Start the server.

   ```bash
   uv run uvicorn backend.app.main:app --reload
   ```

   Then open http://localhost:8000/docs to try it from the browser.

## Tests

The tests use their own database, so they never touch your data. Create it once:

```bash
docker compose exec postgres createdb -U upi offline_payment_test
```

Then run:

```bash
uv run pytest
```

They check that money moves correctly, that a payment without enough balance is rejected, that a retry doesn't charge twice, and that two payments sent at the same moment can't spend the same money.

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/health` | Check the server and database |
| POST | `/accounts` | Create an account |
| GET | `/accounts` | List accounts |
| GET | `/accounts/{id}` | See one account |
| POST | `/transactions` | Send money |
| GET | `/transactions/{id}` | See one payment |

## Not done yet

- There is no login, so anyone can send from any account. Don't put this on the public internet yet.

## What's next

1. Login and user identity
2. Paying while offline, settled when the phone reconnects
3. Passing a payment through other devices until it reaches the internet
4. A website with user pages and an admin panel
5. An Android app

Why I made the choices I did is written in [docs/decisions.md](docs/decisions.md).
