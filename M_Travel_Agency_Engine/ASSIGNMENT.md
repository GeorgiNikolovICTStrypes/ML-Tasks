# Travel Agency Engine

**Difficulty:** Backend engineering and algorithms  
**Project:** A reservation API with a fixed frontend and an exact route optimizer  
**Technology:** Python 3.12+, Django, Django REST Framework, PostgreSQL

## The challenge

Implement the backend for the vacation reservation system supplied in `reference/frontend.zip` and `reference/Travel agency - OpenAPI definition.html`. The provided Vue frontend **must work without any source-code modifications**. Your backend must run at `http://127.0.0.1:8080` (the frontend's Vite proxy targets port 8080).

This extends the original API with database-safe reservations and a separate route optimization endpoint. The new functionality must not break the original API.

## Original API: preserve all 15 operations

The HTML reference defines five operations for each of the three resources:

| Resource | Create | List | Detail | Update | Delete |
|---|---|---|---|---|---|
| Holidays | `POST /holidays` | `GET /holidays` | `GET /holidays/{holidayId}` | `PUT /holidays` | `DELETE /holidays/{holidayId}` |
| Locations | `POST /locations` | `GET /locations` | `GET /locations/{locationId}` | `PUT /locations` | `DELETE /locations/{locationId}` |
| Reservations | `POST /reservations` | `GET /reservations` | `GET /reservations/{reservationId}` | `PUT /reservations` | `DELETE /reservations/{reservationId}` |

**Compatibility details that must not be changed:**

- `PUT` endpoints receive the resource ID **in the JSON request body**, not in the URL.
- Holiday write DTOs use a numeric `location` ID; Holiday response DTOs contain a nested `location` object.
- Reservation write DTOs use a numeric `holiday` ID; Reservation response DTOs contain a nested Holiday object, including its Location.
- List endpoints return a **JSON array**, not a paginated DRF object. Sort by ascending ID for deterministic output.
- Successful delete operations return HTTP `200` with the JSON boolean `true`.
- The original specification documents HTTP `200` for successful create operations. Preserve that status in the compatibility API.
- `price` may arrive as a decimal string but must be returned as a JSON number. Store monetary values with PostgreSQL `NUMERIC` or Django `DecimalField` rather than floating-point arithmetic.
- `GET /holidays` supports `location` (case-insensitive city or country match), `startDate` (exact date), and `duration` (exact integer); simultaneous filters are combined with AND.
- Do not introduce mandatory authentication on these original endpoints: the provided frontend has no login flow.

The original HTML definition remains the authority for DTO field names and shapes. When the requirements here specify stricter validation or transactional behavior, apply them without changing the frontend contract.

## Relational schema and reservation rules

Design appropriate Django models and constraints for `Location`, `Holiday`, `Reservation` and `TransferCost`. Required fields follow the DTOs from the HTML reference. Internally, store `Holiday.total_capacity` and derive the API field `freeSlots` as:

`freeSlots = total_capacity - number_of_active_reservations`

A reservation occupies **one** place. There are no soft-deleted reservations in this exam. On Holiday creation, the incoming `freeSlots` sets the initial capacity. On Holiday update, the incoming `freeSlots` is the desired **remaining** capacity, so the resulting total capacity must account for existing reservations.

- Reject negative capacity, negative price, invalid dates, non-positive duration, unknown location IDs, and invalid contact fields.
- A new reservation must fail with `409` and `code: NO_FREE_SLOTS` when no places remain.
- Deleting a reservation releases one place. Repeating a deletion must not release a second place.
- Updating a reservation to another Holiday must be atomic: release the former place and take one place on the destination. If the destination is full, the original reservation remains unchanged.
- Reject deletion of a Holiday with active reservations (`409 HOLIDAY_HAS_RESERVATIONS`) and of a Location used by a Holiday (`409 LOCATION_IN_USE`).

### Concurrency requirement

Two concurrent requests must **not** reserve the last free place successfully. Use a PostgreSQL transaction-safe mechanism such as `SELECT ... FOR UPDATE` or a conditional atomic update. A Python-only `if freeSlots > 0` check is insufficient. Demonstrate the behavior with an integration test that uses separate PostgreSQL connections. Also test simultaneous reservation moves involving two different Holidays; the implementation must not deadlock due to inconsistent lock order.

## Exact route optimization: permutations

Implement a **new** endpoint, independent of the original 15 operations:

`POST /routes/optimize`

Request:

```json
{"startLocationId": 1, "visitLocationIds": [2, 3, 4], "returnToStart": true}
```

Transfer costs are directed database records with `(from_location_id, to_location_id, cost)` and must have unique directed pairs. A cost can differ by direction. You must choose an order that visits **every destination exactly once**, starting at `startLocationId` and returning to it only when `returnToStart` is `true`.

The objective is **the lowest total cost**, not the shortest geometric distance or the lowest number of stops. The algorithm must be exact, not a greedy approximation. Accept 1–10 distinct destination IDs, excluding the starting location. If multiple routes have the same minimum cost, return the route with the lexicographically smallest sequence of destination IDs.

Successful response:

```json
{"route": [1, 3, 2, 4, 1], "totalCost": "57.50", "returnToStart": true}
```

The example route and cost are illustrative, not the expected result for the supplied CSV. Return `400` for duplicate IDs, unknown IDs or an invalid number of stops. Return `422` with `code: NO_VALID_ROUTE` if no complete path exists using the available directed edges. Do not invent missing edges. Implement the algorithm yourself using permutations, branch-and-bound or dynamic programming; do not call an external routing service.

## Starter data and verification

The `reference/` directory contains the **original frontend ZIP and OpenAPI HTML**, unchanged. The `data/` directory contains transfer-cost and location CSV examples. You must supply a repeatable import command or fixture loader for the sample data.

Test all original resource operations, the unchanged frontend workflow, concurrent reservations, moving a reservation to a full Holiday, database constraints, asymmetric transfer costs, missing edges, and deterministic tie-breaking. Include a test comparing the optimizer with exhaustive permutations for a small case and a performance test for a larger case.

## Running the frontend

Unpack `reference/frontend.zip`, enter the extracted `Travel_Agency` directory, run `npm install` and then `npm run dev`. Open `http://localhost:5173/`. Run Django on port 8080; Vite forwards `/travel-agency/...` to Django `/...`.

## Submission

Submit backend source code, migrations, tests, `.env.example`, data import procedure, and a README documenting the concurrent-reservation design and route algorithm complexity. Demonstrate the original frontend without modifying it. The starter files provide integration points but **not** a complete backend implementation.

## Supplied practical materials

The `starter/` project includes relational models and an implemented Location resource as an illustration of the original contract. Holidays, Reservations, transaction-safe capacity and the exact optimizer remain your work. Use `reference/` for the untouched frontend and OpenAPI HTML. See `REQUEST_RESPONSE_EXAMPLES.md`, `CONCURRENCY_TEST_GUIDE.md` and `starter/client/contract_probe.py`. The existing tests are examples, not exhaustive acceptance coverage.
