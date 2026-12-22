# Travel Agency Engine — DTO

These examples are derived from the supplied HTML OpenAPI definition, not invented API names. Responses must match the provided frontend's field names and nested structures.

## Location

```http
POST /locations
Content-Type: application/json

{"country":"Bulgaria","city":"Plovdiv","street":"Main","number":"12","imageUrl":"https://example.test/plovdiv.jpg"}
```

`GET /locations` returns a JSON **array** of objects with `id`, `country`, `city`, `street`, `number`, `imageUrl`.

## Holiday

```http
POST /holidays
Content-Type: application/json

{"title":"Weekend trip","startDate":"2027-05-15","duration":3,"price":349.00,"freeSlots":2,"location":1}
```

A successful holiday **response** uses a nested `location` object. Its `freeSlots` is the remaining capacity calculated from active reservations.

## Reservation

```http
POST /reservations
Content-Type: application/json

{"contactName":"Sample Customer","phoneNumber":"+359888123456","holiday":1}
```

A successful reservation response includes nested `holiday`, which includes nested `location`. `PUT /reservations` includes `id` inside the JSON request body.

## Concurrency and search

Do not add the last free place twice. For updates that move a reservation between holidays, acquire locks in a consistent order. `POST /routes/optimize` is a new endpoint and **must not change** the original 15 operations.
