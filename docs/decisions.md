# Design decisions

All my decisions will be noted down here along with a brief explanation of what they mean.


# Decisions

## 1) why accounts are locked in ID order

**DECISION:** A transfer locks both the accounts involved with 'SELECT ... FOR UPDATE', and is ordered by ID.

**Why:** Without locking them down, two different payments could both see the same balance and spend it.
Without a fixed order, Alice paying Bob while Bob pays Alice could be a deadlock.

**Trade-off** payments that involve the same accounts wait for each other

## 2) Client creates transaction ID

**Decision:** The transaction ID comes from the client rather than being generated on the server.

**Why:** The server could process a payment and the reply could be lost. If the server created the ID, the retry would look like a new payment and pay twice. With a client ID, the retry carries the same ID.

**Trade-off:** The client must create the ID once, save it before sending and reuse it on every retry. A client that makes a new ID per retry will pay twice.

## 3) Check for duplicates after locking

**Decision:** The idempotency record is looked up after both accounts are locked.

**Why:** Checked before locking, two identical requests arriving together could both find nothing and both proceed. After locking, the second waits for the first to commit and then finds its record.

**Trade-off:** A duplicate request also has to wait for the locks, even though it moves no money.

## 4) Save rejected payments

**Decision:** A payment refused for insufficient funds is stored as `REJECTED`, with its idempotency record.

**Why:** A retry must get the same answer. Otherwise a payment that was refused could succeed later, after money arrives, when the payee already believes it failed. It also leaves an audit trail.

**Trade-off:** The tables also grow with failed attempts. Paying again needs a new transaction ID.

## 5) Keep both a ledger and a stored balance

**Decision:** Each account stores its balance, and each confirmed payment also writes one debit and one credit to the ledger, in the same database commit.

**Why:** The balance is quick to read and lock. The ledger explains why the balance is what it is. A unique constraint allows only one debit and one credit per transaction.

**Trade-off:** The same information is held twice. Every change to a balance must go through code that also writes the ledger.

## 6) No Redis cache for now

**Decision:** Duplicate detection uses only PostgreSQL.

**Why:** The record has to be saved in the same commit as the money. A cache can lose entries, and writing to it is separate from that commit, so it cannot be what prevents double payment.

**Trade-off:** Every request does one extra database lookup. A cache could be added in front of the database later, if measurements show the lookup is slow.


# Known limitations

- Payers are not authenticated yet, so anyone can send a payment from any account.
- If the same ID arrives at the same moment with different accounts, the second request currently fails with a database error. No money moves twice, but the reply is not clean.
- The test for simultaneous payments covers two payments from one account. Opposite payments (Alice to Bob while Bob pays Alice) are not tested yet.



