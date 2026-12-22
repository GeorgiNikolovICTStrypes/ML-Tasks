# Practical PostgreSQL concurrency test (candidate implementation required)

Create a Holiday with `total_capacity=1`. Using **two separate Django database connections** and a synchronization barrier, attempt two `POST /reservations` requests for the same Holiday at the same time. Exactly one must succeed; one must fail with `409 NO_FREE_SLOTS`. Confirm the final reservation count is 1 and the remaining capacity is 0.

Repeat with a move from Holiday A to B while another request moves from B to A. Do not lock rows in inconsistent order; document a deterministic lock order.

`pytest.mark.django_db(transaction=True)` or Django `TransactionTestCase` with PostgreSQL must be used. An SQLite test is not valid proof of row-locking behavior. The starter deliberately does not contain a pretend passing test for this property.
